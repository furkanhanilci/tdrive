"""Frozen frame contract test, simulation timestamps only. Never operates the vehicle."""
import json,sys,time
from pathlib import Path
import numpy as np
import os

from astra_policy import Evidence,Selector,geometry,semantic_risk
from mapfree import occupancy,Corridor

def extract(folder,field):
    for path in sorted(folder.glob('*.log')):
        for line in path.read_text().splitlines():
            if line.startswith('{'):
                row=json.loads(line)
                if field in row:return row
    raise ValueError('missing '+field)

def exercise(folder,live=False):
    obs=np.load(Path(os.getenv('ASTRA_INPUT_DIR','.local'))/'scene_occluded_ped_0.npz')
    frame=int(obs['frame'])
    by={k:extract(folder,k) for k in ('flow','dit','scores','tracks','horizons')}
    if live and any('frame' not in row for row in by.values()):raise ValueError('unstamped output')
    if any(int(row['frame'])!=frame for row in by.values() if 'frame' in row):raise ValueError('misaligned')
    speed=float(np.linalg.norm(obs['hist'][-1,3:5]))
    tracks=by['tracks']['tracks']
    occ=occupancy(obs['radar'].tobytes(),tracks)
    road,support,detected=Corridor().read(obs['arr_0'],(0.,0.,0.),(50.,0.))
    state,risk=semantic_risk(by['scores']['scores'],by['horizons']['horizons'],occ['shadow']>0,tracks)
    stamp=Evidence(frame,frame*50,50)
    packets={k:(stamp,by[k][k]) for k in ('flow','dit')}
    packets['geo']=(stamp,geometry(speed,road,risk))
    def screen(p):
        return np.min(np.diff(np.r_[0,p[:,0]]))>=-.05 and max(abs(p[:4,1]-np.interp(p[:4,0],*road.T)))<1.
    def guard(before,after):
        return screen(after) and max(abs(before[:,1]-after[:,1]))<.4
    world=None
    if live or (folder/'finished.json').exists() and 'world' in json.loads((folder/'finished.json').read_text())['roles']:
        from future_world import validate_response
        result=extract(folder,'world')
        for row in [*by.values(),result]:
            Evidence(row['gen_id'],row['source_ms'],row['ttl_ms']).check(frame,frame*50)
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
        accepted={}
        def guard(before,after):
            if not screen(after) or max(abs(before[:,1]-after[:,1]))>=.4:return False
            lane=local_path(np.vstack(([0.,0.],after[:,:2])),[0.,0.,0.])
            want=2*(after[1,0]-speed)
            steer,delta=Lateral().command(lane,speed,float(obs['vy']),float(obs['r']),0.,want,False)
            ay=speed**2*np.tan(delta)/2.86
            if not emergency and ((ay/3.2)**2+(want/(3.5 if want>=0 else 6.5))**2>1 or not detected):return False
            accepted.update(steer=steer,want=want)
            return True
    agent=Selector()
    t=time.monotonic_ns()
    args=(packets,frame,frame*50,speed,tracks,[0.,0.],screen,guard)
    path,events=agent.select(*args,world)
    payload=dict(scope='pool_replay',m26=world is not None,m26_veto=agent.world_veto,frame=frame,v=speed,tracks=len(tracks),occ=occ,
                          lane=bool(detected),state=state,risk=risk,attempts=events,
                          elapsed_ms=(time.monotonic_ns()-t)/1e6,path=path.tolist() if path is not None else None)
    if live:
        if path is None:raise RuntimeError('M11 abstained')
        gate_start=t
        steer,want=accepted['steer'],accepted['want']
        u=servo.handoff(speed,float(obs['a']),int(obs['gear']),want,float(obs['pitch']),emergency)
        payload.update(scope='single_sim_tick',want=want,ax_measured=float(obs['a']),ax_ref=servo.ref,gate_start=gate_start,emergency=emergency,
                       reference=events[-1]['receipt'],cmd=[max(u,0.),steer,max(-u,0.)])
    print(json.dumps(payload,allow_nan=False),flush=True)
    # Off-path evaluation only, after flushing the sole authorised result.
    if '--audit' in sys.argv:
        rows={}
        for label,forecast,legacy in [('legacy',None,True),('scale_only',None,False),('active',world,False)]:
            probe=Selector()
            p,ev=probe.select(*args,forecast,diagnose=True,legacy=legacy)
            if label=='active' and not np.array_equal(p,path):raise ValueError('different action during audit')
            rows[label]=dict(attempts=ev,**probe.diagnostics)
        (folder/'audit.json').write_text(json.dumps(rows,allow_nan=False,indent=2))
if __name__=='__main__':exercise(Path(sys.argv[1]),live="--live" in sys.argv)
