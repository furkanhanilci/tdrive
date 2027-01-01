"""One CPU worker per episode. No simulator import, actor handle or world map."""
import json
import sys
import os
from experiment_arms import configure,semantic,Reference
import time
from pathlib import Path

import numpy as np
import torch
from astra_policy import Evidence, Selector, geometry, semantic_risk
from control import hazards
from dynamics import local_path, Lateral
from future_world import validate_response,fingerprint
from generation import nav, publish, receive, validate_packet
from heads import LampTracker,observe
from longitudinal import Longitudinal
from mapfree import Corridor, admissible, SELECTION_KNOTS, occupancy, follow_borders
from vcu import plan_request
from single_planner import Single, planner_of


def usable_segments(path):
    # Match the minimum segment length in dynamics.local_path, including origin.
    return bool(np.any(np.linalg.norm(np.diff(np.vstack(([0.,0.],path[:,:2])),axis=0),axis=1)>.05))


class Episode:
    single=None
    junction=None

    def __init__(self):
        self.arm=os.environ.get('ASTRA_ARM','full')
        self.reference=Reference(self.arm) if self.arm.startswith('rb') else None
        self.single=planner_of(self.arm)
        if self.single:
            self.agent=Single(self.single)
            from layered import Layered
            self.layered=Layered.from_env()
        elif not self.reference:
            self.agent=Selector(True)
            configure(self.agent,self.arm)
        self.junction=None
        if self.single or self.reference:
            from junction import Junction
            self.junction=Junction()
        self.lamp = LampTracker()
        self.corridor = Corridor()
        self.lon, self.lat = Longitudinal(), Lateral()
        self.delta = 0.
        self.last = None

    def fuse(self,folder,frame,meta,read,occ,tracks,speed,road,lamp,deadline):
        """Three families, semantics and the world model of the AETHRA arms. Not used by a thesis arm."""
        scores=read('scores')
        state,risk=semantic(self.arm,scores['scores'],read('horizons')['horizons'],occ['shadow']>0,
                                 tracks,scores['semantic_json'])
        pools=dict(flow=read('flow')['flow'],dit=read('dit')['dit'],
                   geo=np.asarray(geometry(speed,road,risk)).tolist())
        publish(folder/'forecast.json',dict(frame=frame,pools=pools,tracks=tracks,speed=speed,lamp=lamp))
        result=receive(folder/'world.json',deadline)
        start=time.monotonic_ns()
        row=validate_packet(result,frame,meta['capture_ns'])['world']
        if self.arm=='no_m26':
            if row['risk'] is not None or row['fingerprint']!=fingerprint(frame,pools,tracks):
                raise ValueError('M26 isolation or generation')
            world=None
        else:
            world=validate_response(row,frame,pools,tracks)
        bev=np.asarray(row['bev'])
        if bev.shape!=(18,8) or not np.isfinite(bev).all() or bev.min()<0 or bev.max()>1:
            raise ValueError('BEV')
        return scores,state,risk,pools,start,world,bev

    def decide(self, folder):
        deadline = time.monotonic()+240
        meta = json.loads((folder/'input.json').read_bytes())
        frame = meta['frame']
        aim = nav(meta['navigation'],frame)[0]
        if type(frame) is not int or self.last is not None and frame <= self.last or self.last is not None and os.environ.get('ASTRA_PIPELINE')!='1' and frame != self.last+1:
            raise ValueError('STALE_DROP')
        first = self.last is None
        dt=.5 if first else (frame-self.last)*.05
        self.last = frame

        def read(k):
            row = receive(folder/(k+'.json'),deadline)
            return validate_packet(row,frame,meta['capture_ns'])

        with np.load(folder/'scene_occluded_ped_0.npz') as data:
            if int(data['frame'])!=frame:
                raise ValueError('STALE_DROP')
            h=data['hist'][-1]
            speed=float(np.linalg.norm(h[3:5]))
            a,gear,pitch=float(data['a']),int(data['gear']),float(data['pitch'])
            vy,r=float(data['vy']),float(data['r'])
            road,_,detected=self.corridor.read(data['arr_0'],tuple(h[:3]),aim)
            perceived=read('tracks')
            tracks=perceived['tracks']
            lamp=observe(data['arr_0'],road,perceived['lamps'])
            self.lamp.support=lamp['seen']
            if first:
                for age in (30,20,10):
                    with np.load(folder/f'scene_occluded_ped_{age}.npz') as past:
                        self.lamp.step(past['arr_0'],road,float(np.linalg.norm(past['hist'][-1,3:5])),dt=.5)
            self.lamp.step(data['arr_0'],road,speed,dt=dt)
            self.lamp.confirm(lamp,0.,speed)
            red,color=self.lamp.target,lamp['label']
            radar=data['radar'].tobytes()
            # Plans reach beyond the fit. Lamps above keep the corridor they were validated on.
            if detected:road=follow_borders(data['arr_0'],road)
        # Thesis arms only. Where the own lane has no paint, a plan may also pass beside the turn curve.
        curve=self.junction.read(meta['navigation'],float(h[2]),frame,bool(detected)) if self.junction else None
        checked=time.monotonic_ns()
        gap,lead,*_=hazards(tracks,local_path(road,[0.,0.,0.]),speed,True)
        emergency=gap<max(.8,.25*speed+(speed**2-lead**2)/11.+.65)
        if red is not None and red<gap:
            lead,gap=0.,red
            emergency=emergency or gap<.25*speed+speed**2/11.+.65
        if emergency:
            # No wait for M03, planners, forecast or QP. Lateral command is held.
            publish(folder/'decision.json',dict(frame=frame,gate_start=checked,emergency=True,
                    cmd=[0.,meta['previous_steer'],.95],reference='BRK-'+str(frame)))
            # The follower must keep seeing the camera threat while no path exists.
            publish(folder/'forecast.json',dict(frame=frame,brk=True,tracks=tracks,lamp=lamp))
            return
        if self.reference:
            if not detected and curve is None:
                raise RuntimeError("lane_missing")
            goal=meta['target_kmh']/3.6
            if curve is not None and self.junction.choose(road,bool(detected)) is road:curve=None
            if curve is not None:goal=min(goal,self.junction.pace(speed))
            cmd,want,ttc=self.reference.command(self,road,speed,a,gear,pitch,vy,r,gap,lead,goal,curve)
            publish(folder/'forecast.json',dict(frame=frame,reference=self.arm,lamp=lamp))
            publish(folder/'decision.json',dict(frame=frame,gate_start=checked,emergency=False,
                    vcu=cmd,reference=self.arm+'-'+str(frame),qp=dict(want=want),speed=speed,ttc=ttc))
            return
        occ=occupancy(radar,tracks)
        if self.single:
            # Nothing but the one planner is waited for. Geometry keeps a fixed risk, it is a reference here.
            state,risk=None,.5
            pools={self.single:read(self.single)[self.single] if self.single!='geo' else np.asarray(geometry(speed,road,risk)).tolist()}
            extra={}
            if self.layered:
                pools,extra=self.layered.correct(self.single,pools,read('scores'),speed=speed,accel=a,yaw_rate=r,
                                                 navigation=meta['navigation'],road=road,seen=bool(detected),tracks=tracks,lamp=red)
            if os.environ.get('THESIS_BOTH')=='1':
                extra['also']=read('flow')['flow'][0]
            publish(folder/'forecast.json',dict(frame=frame,single=self.single,pools=pools,**extra,tracks=tracks,speed=speed,lamp=lamp))
            start,world,bev=time.monotonic_ns(),None,None
        else:
            scores,state,risk,pools,start,world,bev=self.fuse(folder,frame,meta,read,occ,tracks,speed,road,lamp,deadline)
        stamp=Evidence(frame,frame*50,50)
        packets={name:(stamp,pool) for name,pool in pools.items()}
        accepted={}
        rejected=[]
        warm=self.lon.prev

        def painted(p):
            return bool(detected) and admissible(p,road,speed,SELECTION_KNOTS)

        def screen(p):
            if np.min(np.diff(np.r_[0,p[:,0]]))<-.05:return False
            if curve is None:return admissible(p,road,speed,SELECTION_KNOTS)
            return painted(p) or self.junction.admits(p,SELECTION_KNOTS)

        def guard(before,after):
            if not screen(after) or max(abs(before[:,1]-after[:,1]))>=.4:
                rejected.append('corridor')
                return False
            if not usable_segments(after):
                rejected.append('degenerate_reference')
                return False
            lane=local_path(np.vstack(([0.,0.],after[:,:2])),[0.,0.,0.])
            self.lon.prev=warm
            slow={} if curve is None or painted(after) else dict(limit=self.junction.pace(speed))
            try:
                want,clearance=self.lon.track(after,speed,a,gap,lead,**slow)
                steer,delta=self.lat.command(lane,speed,vy,r,self.delta,want,False)
            except ValueError as exc:
                rejected.append(str(exc))
                return False
            ay=speed**2*np.tan(delta)/2.86
            if abs(ay)<3.2 and (ay/3.2)**2+(want/(3.5 if want>=0 else 6.5))**2>1:
                # Re-solve the same path within the exact remaining traction budget.
                radius=float(np.sqrt(1-(ay/3.2)**2))*(1-1e-7)
                try:
                    want,clearance=self.lon.track(after,speed,a,gap,lead,radius=radius,**slow)
                except ValueError as exc:
                    rejected.append(str(exc))
                    return False
            if (ay/3.2)**2+(want/(3.5 if want>=0 else 6.5))**2>1 or not detected and curve is None:
                rejected.append('envelope' if detected or curve is not None else 'lane_missing')
                return False
            accepted.update(steer=steer,delta=delta,want=want,clearance=clearance,ay=ay)
            return True

        if self.arm=='no_bev':
            bev=None
        before=self.agent.step
        path,events=self.agent.select(packets,frame,frame*50,speed,tracks,[0.,0.],screen,guard,world,bev=bev)
        if path is None or self.agent.step!=before+1:
            self.lon.prev=warm
            publish(folder/'abstain.json',dict(frame=frame,events=events,reasons=rejected,
                                               veto=self.agent.world_veto))
            if path is not None:raise RuntimeError('M11 invalid state advance')
            # Recorded failure, no substitute path. M13 may only stop the vehicle.
            publish(folder/'decision.json',dict(frame=frame,gate_start=start,checked_ns=checked,emergency=False,
                    fallback='planner abstained' if self.single else 'M11 abstained',cmd=[0.,meta['previous_steer'],.45],reference='MRC-'+str(frame),
                    attempts=events,rejected=rejected,world_veto=self.agent.world_veto,
                    gru_steps=self.agent.step,state=state,risk=risk,signal=color,speed=speed,ax=a))
            return
        self.delta=accepted['delta']
        q=plan_request(speed,self.lon.prev,self.delta,meta['target_kmh']/3.6)
        publish(folder/'decision.json',dict(frame=frame,gate_start=start,checked_ns=checked,
                emergency=False,vcu=q,
                reference=events[-1]['receipt'],attempts=events,world_veto=self.agent.world_veto,
                rejected=rejected,gru_steps=self.agent.step,state=state,risk=risk,signal=color,
                qp=accepted,path=path.tolist(),speed=speed,ax=a))


if __name__=='__main__':
    torch.set_num_threads(1)
    agent=Episode()
    for line in sys.stdin:
        folder=Path(json.loads(line))
        agent.decide(folder)
        publish(folder/'cpu.done',dict(frame=agent.last,end_ns=time.monotonic_ns()))
