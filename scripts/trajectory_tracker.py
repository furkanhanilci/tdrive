"""Independent M13/M14 realisation of immutable M11 receipts. No planner substitutes."""
import json
import math
import os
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
from mapfree import Corridor, admissible, read_borders
from vcu import plan_request,project_path
from vision import Tracker,radar_points,to_world,to_body

# No admissible M11 path: brake gently in the measured lane. This can only stop the car.
STOP_BRAKE=.45
MAX_STEER=math.radians(70)  # wheel angle of a full raw steering command, measured on 2382 commands


class Stop:
    """Brake level of a controlled stop.

    PhysX locks the wheels below .5 m/s at any brake above zero, one -10 m/s2 tick.
    Release above that, coast to rest and hold. A car that rolls on or gains speed is
    braked until rest, so the stop always ends.
    """
    def __init__(self):
        self.low=None
        self.ticks=0

    def step(self,v):
        level=STOP_BRAKE*min(1.,max(0.,(v-.6)/.5))
        if level:
            if self.low is None:return level
        elif self.low is None:
            self.low=v
        self.low=min(self.low,v)
        self.ticks+=1
        if v<=.05 or self.ticks>20 or v>self.low+.1:
            self.ticks=21
            return STOP_BRAKE
        return 0.


def steering_line(future,road,v):
    """The M11 path ahead of the car, continued beside the measured lane where it ends within the look-ahead.

    The end of a stop plan can be centimetres away while the car still rolls. The line to that remainder
    points anywhere. Only the steering looks past the end, the speed still follows the plan to its stop.
    """
    line=np.vstack(([0.,0.],future))
    look=min(13.,max(4.,3.4+.62*v))
    end=future[-1]
    if np.linalg.norm(np.diff(line,axis=0),axis=1).sum()>=look:return line
    x=np.arange(max(end[0],1.)+1.,41.)
    beside=np.c_[x,np.interp(x,*road.T)+end[1]-np.interp(end[0],*road.T)]
    return np.vstack(([0.,0.],future[future[:,0]>=2.],beside))


def open_road(road,painted,gap,red,navigation,top):
    """Straight, empty and with its painted lane read to 50 m, so that `top` needs less than 1 m/s2 sideways."""
    near=road[road[:,0]<=50.]
    bend=2*abs(np.polyfit(near[:,0],near[:,1],2)[0])
    return bool(painted.mean()>=.7 and painted[-4:].any() and bend*top*top<=1. and gap>=60. and red is None
                and navigation['maneuver']=='straight')


class Follow:
    def __init__(self):
        self.last=None
        self.corridor=Corridor()
        self.junction=self.curve=None
        self.keeps,self.approved=os.environ.get('ASTRA_ARM','').startswith('thesis_'),None
        if os.environ.get('ASTRA_ARM','').startswith(('thesis_','rb')):
            from junction import Junction
            self.junction=Junction()
        self.lamp=LampTracker()
        self.lamp_frame=None
        self.radar=Tracker()
        self.lat=Lateral()
        self.lon=Longitudinal()
        self.delta=0.
        self.braking=False
        self.stop=Stop()
        self.cap=None
        self.open=0

    def usable(self,plan,f):
        """The newest plan, or in a thesis arm the approved one before it while that is young enough.

        One planner drives there, so a refused keyframe has no second family to turn to. Hazards, the lane
        envelope and the age limit are checked again in every tick, whichever of the two plans is used.
        """
        d=plan['decision']
        if not self.keeps or d['emergency']:self.approved=None
        elif not d.get('fallback'):self.approved=plan
        elif self.approved is not None and f-self.approved['decision']['frame']<48:return self.approved
        return plan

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
        self.curve=self.junction.read(m['navigation'],h,f,bool(ok)) if self.junction else None
        red,color=self.lamp.step(image,road,v,dt=.05)
        if plan.get('lamp') and d['frame']!=self.lamp_frame:
            self.lamp_frame=d['frame']
            self.lamp.confirm(plan['lamp'],float(np.hypot(x-plan['origin'][0],y-plan['origin'][1])),v)
            red=self.lamp.target
        # Plans and obstacles reach beyond the fit. Lamps above keep the corridor they were validated on.
        painted=None
        if ok:road,painted=read_borders(image,road)
        self.radar.step(f,pose,v,[],radar_points((folder/'radar.f32').read_bytes()),road=road if ok else None)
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
        base=m['target_kmh']/3.6
        top=max(base,m.get('ceiling_kmh',0.)/3.6)
        self.open=self.open+1 if top>base and ok and open_road(road,painted,gap,red,m['navigation'],top) else 0
        # One second of open road raises the limit. It returns at 1.5 m/s2.
        self.cap=top if self.open>=20 else max(base,(self.cap or base)-.075)
        result=dict(frame=f,gate_start=t,speed=v,ax=acc,plan_frame=d['frame'],age_ms=age*50,
                    signal=color,reference=d['reference'],emergency=False)
        used=self.usable(plan,f)
        drawn=used['decision']['frame']
        limit=max(.8,.25*v+(v*v-lead*lead)/11.+.65)
        if self.braking and v>.1:
            # Slowing down shrinks the limit by itself. Release needs a cleared gap.
            limit+=1.+.25*v
        reason='threat' if gap<limit else None
        if reason is None:
            try:
                q=self.follow(m,used,f-drawn,road,ok,pose,v,acc,lateral,yaw,gap,lead,red)
                self.braking=False
                self.stop=Stop()
                if used is not plan:
                    result.update(kept=True,plan_frame=drawn,age_ms=(f-drawn)*50,reference=used['decision']['reference'])
                return dict(result,**q)
            except ValueError as exc:
                reason=str(exc)
        self.lon.prev=None
        self.braking=reason in ('threat','predicted overlap')
        if self.braking:
            self.stop=Stop()
            return dict(result,emergency=True,brake_reason=reason,
                        cmd=[0.,m['previous_steer'],.95],reference='BRK-'+str(f))
        steer=self.keep_lane(road if ok else self.curve,v,acc,lateral,yaw,m['previous_steer'])
        return dict(result,fallback=reason,cmd=[0.,steer,self.stop.step(v)],reference='MRC-'+str(f))

    def keep_lane(self,road,v,acc,lateral,yaw,previous):
        """Steering of a controlled stop, along the lane the camera measures. Without one the angle is held."""
        self.delta=previous*MAX_STEER
        if road is None or v<1.:return previous
        try:_,self.delta=self.lat.command(local_path(road,[0.,0.,0.]),v,lateral,yaw,self.delta,min(0.,acc),False)
        except ValueError:return previous
        return self.delta/MAX_STEER

    def follow(self,m,plan,age,road,ok,pose,v,acc,lateral,yaw,gap,lead,red):
        """Track the authorised M11 path. ValueError names why it is not admissible now."""
        d,origin=plan['decision'],plan['origin']
        if d['emergency'] or d.get('fallback'):
            raise ValueError('no_path: '+str(d.get('fallback') or 'emergency plan'))
        if not ok and self.curve is None:raise ValueError('lane_missing')
        if not 0<=age<48:raise ValueError(f'STALE_DROP plan age {age}')
        if not d['attempts'][-1]['accepted']:raise ValueError('no_path: rejected')
        p,times=project_path(d['path'],origin,pose,age*.05)
        # Guard the near-time lane envelope again, including late paths.
        painted=ok and admissible(p,road,v)
        if not painted and not (self.junction and self.junction.admits(p)):
            raise ValueError('reprojected path outside corridor')
        future=p[p[:,0]>0.,:2]
        if not len(future):raise ValueError('no forward reference')
        limit=self.cap
        if painted:
            lane=local_path(steering_line(future,road,v),[0.,0.,0.])
        else:
            from junction import onward
            lane=local_path(onward(future,self.curve,min(13.,max(4.,3.4+.62*v))),[0.,0.,0.])
            limit=min(limit,self.junction.pace(v))
        want,clearance=self.lon.track(p,v,acc,gap,lead,times=times,limit=limit,stop=red)
        _,delta=self.lat.command(lane,v,lateral,yaw,self.delta,want,False)
        ay=v*v*np.tan(delta)/2.86047
        if abs(ay)>=3.2:raise ValueError('lateral')
        radius=np.sqrt(1.-(ay/3.2)**2)
        if max(self.lon.prev)>3.5*radius or min(self.lon.prev)<-6.5*radius:
            want,clearance=self.lon.track(p,v,acc,gap,lead,radius=float(radius),times=times,limit=limit,stop=red)
        self.delta=delta
        return dict(vcu=plan_request(v,self.lon.prev,delta,limit),
                    qp=dict(want=want,ay=ay,clearance=clearance),attempts=d['attempts'])


if __name__=='__main__':
    agent=Follow()
    for line in sys.stdin:
        folder=Path(json.loads(line))
        publish(folder/'follow.json',agent.decide(folder))
