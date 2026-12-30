"""Independent M13/M14 realisation of immutable M11 receipts. No planner substitutes."""
import json
import sys
from pathlib import Path
import time
import cv2
import numpy as np
cv2.setNumThreads(1)
from control import hazards
from dynamics import local_path,Lateral
from generation import publish,nav
from heads import LampTracker
from longitudinal import Longitudinal
from mapfree import Corridor
from vcu import plan_request,project_path
from vision import Tracker,radar_points,to_world,to_body


class Follow:
    def __init__(self):
        self.last=None
        self.corridor=Corridor()
        self.lamp=LampTracker()
        self.radar=Tracker()
        self.lat=Lateral()
        self.lon=Longitudinal()
        self.delta=0.

    def decide(self,folder):
        m=json.loads((folder/'input.json').read_bytes())
        f=m['frame']
        if type(f)!=int or self.last is not None and f!=self.last+1:raise ValueError('generation')
        self.last=f
        plan=m['plan']
        d=plan['decision']
        age=f-d['frame']
        t=m['gate_ns']
        a=m['state']
        x,y,h,vx,vy,*_=a['hist']
        pose=(x,y,h)
        v=float(np.hypot(vx,vy))
        acc=float(a['a'])
        if a['frame']!=f:raise ValueError('STALE_DROP')
        image=np.fromfile(folder/'front.bgra',np.uint8).reshape(540,960,4)
        road,_,ok=self.corridor.read(image,pose,nav(m['navigation'],f)[0])
        red,color=self.lamp.step(image,road,v,dt=.05)
        self.radar.step(f,pose,v,[],radar_points((folder/'radar.f32').read_bytes()))
        tracks=self.radar.predict(f,pose)
        lateral,yaw=float(a['vy']),float(a['r'])
        origin=plan['origin']
        for obj in plan['tracks']:
            # Re-project measured velocities along with the centres.
            u,w=to_body(pose,*to_world(origin,obj['x']+.05*age*obj['vx'],obj['y']+.05*age*obj['vy']))
            dx,dy=to_body((0,0,pose[2]),*to_world((0,0,origin[2]),obj['vx'],obj['vy']))
            tracks.append(dict(obj,x=u,y=w,vx=dx,vy=dy))
        gap,lead,*_=hazards(tracks,local_path(road,[0.,0.,0.]),v,True)
        if red is not None and red<gap:gap,lead=red,0.
        result=dict(frame=f,gate_start=t,speed=v,ax=acc,plan_frame=d['frame'],age_ms=age*50,
                    signal=color,reference=d['reference'],emergency=False)
        if gap<max(.8,.25*v+(v*v-lead*lead)/11.+.65) or d['emergency']:
            self.lon.prev=None
            return dict(result,emergency=True,cmd=[0.,m['previous_steer'],.95],reference='BRK-'+str(f))
        if not ok or not 0<=age<48 or not d['attempts'][-1]['accepted']:
            raise ValueError(('corridor or STALE_DROP',ok,age))
        p,times=project_path(d['path'],origin,pose,age*.05)
        # Guard the near-time lane envelope again, including late paths.
        if np.max(abs(p[:4,1]-np.interp(p[:4,0],*road.T)))>=1.:
            raise ValueError('reprojected path outside corridor')
        future=p[p[:,0]>0.,:2]
        if not len(future):raise ValueError('no forward reference')
        lane=local_path(np.vstack(([0.,0.],future)),[0.,0.,0.])
        want,clearance=self.lon.track(p,v,acc,gap,lead,times=times)
        _,delta=self.lat.command(lane,v,lateral,yaw,self.delta,want,False)
        ay=v*v*np.tan(delta)/2.86047
        if abs(ay)>=3.2:raise ValueError('lateral')
        radius=np.sqrt(1.-(ay/3.2)**2)
        if max(self.lon.prev)>3.5*radius or min(self.lon.prev)<-6.5*radius:
            want,clearance=self.lon.track(p,v,acc,gap,lead,radius=float(radius),times=times)
        self.delta=delta
        return dict(result,vcu=plan_request(v,self.lon.prev,delta,m['target_kmh']/3.6),
                    qp=dict(want=want,ay=ay,clearance=clearance),attempts=d['attempts'])


if __name__=='__main__':
    agent=Follow()
    for line in sys.stdin:
        folder=Path(json.loads(line))
        publish(folder/'follow.json',agent.decide(folder))
