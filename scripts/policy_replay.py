"""CPU policy for a single simulation generation. No CARLA actuator handle."""
import json,sys,time
from pathlib import Path
import numpy as np
import os

from astra_policy import Evidence,Selector,geometry,semantic_risk
from mapfree import occupancy,Corridor

def extract(folder,field):
    found=None
    for path in sorted(folder.glob('*.log')):
        for line in path.read_text().splitlines():
            if line.startswith('{'):
                row=json.loads(line)
                if field in row:
                    if found is not None: raise ValueError('duplicate packet '+field)
                    found=row
    if found is not None:return found
    raise ValueError('missing '+field)

def exercise(folder,live=False):
    with np.load(Path(os.getenv('ASTRA_INPUT_DIR','.local'))/'scene_occluded_ped_0.npz') as source:
        obs={key:source[key] for key in ('frame','hist','radar','arr_0','a','vy','r','last_u','gear','pitch') if key in source}
    frame=int(obs['frame'])
    by={k:extract(folder,k) for k in ('flow','dit','scores','tracks','horizons')}
    if live and any('frame' not in row for row in by.values()):raise ValueError('unstamped output')
    if any(int(row['frame'])!=frame for row in by.values() if 'frame' in row):raise ValueError('misaligned')
    speed=float(np.linalg.norm(obs['hist'][-1,3:5]))
    tracks=by['tracks']['tracks']
    occ=occupancy(obs['radar'].tobytes(),tracks)
    road,support,detected=Corridor().read(obs['arr_0'],(0.,0.,0.),(50.,0.))
    state,risk=semantic_risk(by['scores']['scores'],by['horizons']['horizons'],occ['shadow']>0,tracks,by['scores']['semantic_json'] if live else by['scores'].get('semantic_json'))
    stamp=Evidence(frame,frame*50,50)
    packets={k:(stamp,by[k][k]) for k in ('flow','dit')}
    packets['geo']=(stamp,geometry(speed,road,risk))
    def screen(p):
        return np.min(np.diff(np.r_[0,p[:,0]]))>=-.05 and max(abs(p[:4,1]-np.interp(p[:4,0],*road.T)))<1.
    def guard(before,after):
        return screen(after) and max(abs(before[:,1]-after[:,1]))<.4
    world=bev=None
    if live or (folder/'finished.json').exists() and 'world' in json.loads((folder/'finished.json').read_text())['roles']:
        from future_world import validate_response
        result=extract(folder,'world')
        for row in [*by.values(),result]:
            Evidence(row['gen_id'],row['source_ms'],row['ttl_ms']).check(frame,frame*50)
        bev=result['world'].get('bev')
        if live and (np.shape(bev)!=(18,8) or not np.isfinite(bev).all() or np.min(bev)<0 or np.max(bev)>1):raise ValueError('BEV')
        world=validate_response(result['world'],frame,{k:p[1] for k,p in packets.items()},tracks)
    if live:
        from dynamics import Lateral,local_path
        from release import Transfer
        from control import hazards
        roadpath=local_path(road,[0.,0.,0.])
        gap,lead,_,_,_=hazards(tracks,roadpath,speed,True)
        emergency=bool(gap<max(.8,.25*speed+(speed**2-lead**2)/11.+.65))
        servo=Transfer()
        servo.u=float(obs['last_u'])
        servo.ref=float(obs['a'])
        from longitudinal import Longitudinal
        from heads import LampTracker
        lamp=LampTracker()
        for age in (30,20,10,0):
            with np.load(Path(os.getenv('ASTRA_INPUT_DIR','.local'))/f'scene_occluded_ped_{age}.npz') as snapshot:
                red,color=lamp.step(snapshot['arr_0'],road,float(np.linalg.norm(snapshot['hist'][-1,3:5])),dt=.5)
        if red is not None and red<gap:
            lead,gap=0.,red
            emergency=emergency or gap<.25*speed+speed**2/11.+.65
        longitudinal=Longitudinal()
        lateral=Lateral()
        accepted={}
        rejected=[]

        def guard(before,after):
            if not screen(after) or max(abs(before[:,1]-after[:,1]))>=.4:return False
            lane=local_path(np.vstack(([0.,0.],after[:,:2])),[0.,0.,0.])
            try:
                longitudinal.prev=None
                if emergency:want,clearance=-6.5,gap
                else:want,clearance=longitudinal.track(after,speed,float(obs['a']),gap,lead)
                steer,delta=lateral.command(lane,speed,float(obs['vy']),float(obs['r']),0.,want,False)
            except ValueError as exc:
                rejected.append(str(exc))
                return False
            ay=speed**2*np.tan(delta)/2.86
            if not emergency and ((ay/3.2)**2+(want/(3.5 if want>=0 else 6.5))**2>1 or not detected):return False
            accepted.update(steer=steer,want=want,clearance=clearance,ay=ay)
            return True
    adapted=live or "--adapted" in sys.argv
    agent=Selector(adapted)
    t=time.monotonic_ns()
    args=(packets,frame,frame*50,speed,tracks,[0.,0.],screen,guard)
    path,events=agent.select(*args,world,bev=bev)
    payload=dict(scope='pool_replay',m26=world is not None,m26_veto=agent.world_veto,frame=frame,v=speed,tracks=len(tracks),occ=occ,
                          lane=bool(detected),state=state,risk=risk,attempts=events,
                          elapsed_ms=(time.monotonic_ns()-t)/1e6,path=path.tolist() if path is not None else None)
    if live:
        if path is None:raise RuntimeError(("M11 abstained",rejected))
        gate_start=t
        steer,want=accepted['steer'],accepted['want']
        u=servo.handoff(speed,float(obs['a']),int(obs['gear']),want,float(obs['pitch']),emergency)
        payload.update(scope='single_sim_tick',signal=color,red=red,qp=accepted,rejections=rejected,want=want,ax_measured=float(obs['a']),ax_ref=servo.ref,gate_start=gate_start,emergency=emergency,
                       reference=events[-1]['receipt'],cmd=[max(u,0.),steer,max(-u,0.)])
    print(json.dumps(payload,allow_nan=False),flush=True)
    # Off-path evaluation only, after flushing the sole authorised result.
    if '--audit' in sys.argv:
        del agent
        rows={}
        labels=['legacy','scale_only','unadapted','active']
        if live:
            labels.extend(['no_world','no_bev','no_forecast','no_router','no_manager','no_interaction'])
        for label in labels:
            # Fresh policy state matches this single decision, not a stateful rollout.
            use_adapter=adapted and label not in ('legacy','scale_only','unadapted')
            forecast=None if label in ('legacy','scale_only','no_world') else world
            support=bev if forecast is not None and label!='no_bev' else None
            if label=='no_forecast':
                # Preserve the perception support, set only predicted overlap to zero.
                forecast={key:np.zeros_like(value) for key,value in world.items()}
            if live:
                accepted.clear()
                rejected.clear()
            probe=Selector(use_adapter)
            if label in ('no_router','no_interaction','no_manager'):
                probe.net.logit_head.audit_remove=label[3:]
            p,ev=probe.select(*args,forecast,diagnose=True,legacy=label=='legacy',bev=support)
            if label=='active' and not np.array_equal(p,path):raise ValueError('different action during audit')
            record=dict(attempts=ev,**probe.diagnostics)
            if live:
                record.update(rejections=list(rejected),abstained=p is None)
                if p is not None:
                    # Read-only replay. No Guardian tokens, IPC commands or writer.
                    counter=Transfer()
                    counter.u=float(obs['last_u'])
                    counter.ref=float(obs['a'])
                    pedal=counter.handoff(speed,float(obs['a']),int(obs['gear']),accepted['want'],float(obs['pitch']),emergency)
                    hypothetical=[max(pedal,0.),accepted['steer'],max(-pedal,0.)]
                    delta=float(np.max(np.abs(np.subtract(payload['cmd'],hypothetical))))
                    if label=='active' and delta>1e-8:raise ValueError('different command during audit')
                    record.update(command=hypothetical,max_abs=delta,want=accepted['want'],
                                  trajectory_max_m=float(np.max(np.linalg.norm(p[:,:2]-path[:,:2],axis=1))))
            rows[label]=record
            del probe
        tmp=folder/'audit.partial'
        tmp.write_text(json.dumps(rows,allow_nan=False,indent=2))
        tmp.replace(folder/'audit.json')
if __name__=='__main__':exercise(Path(sys.argv[1]),live="--live" in sys.argv)
