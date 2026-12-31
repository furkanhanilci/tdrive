"""Measurement-time 2-pass association in CARLA world coordinates (y right)."""
import math
import numpy as np
from .track_filter import MotionFilter


class Multi:
    def __init__(self):
        self.frame=-1
        self.filters={}
        self.uid=0
        self.matches=[]

    def update(self,frame,pose,points,radar=()):
        if frame<self.frame:raise ValueError("stale detection")
        if frame==self.frame:return
        self.frame=frame
        self.matches=[]
        self.filters={k:f for k,f in self.filters.items() if frame-f.frame<=6}
        px,py,yaw,speed=pose
        c,b=math.cos(yaw),math.sin(yaw)
        used=set()
        taken=[]
        # Strong observations seed tracks. Low confidence can only continue one.
        for x,y,k,score in sorted(points,key=lambda z:-z[3]):
            if not all(map(math.isfinite,(x,y,score))) or not (0<x<35 and abs(y)<6 and .2<=score<=1):continue
            kind='vehicle' if k in (3,6,8) else 'pedestrian'
            if any(kind==t and abs(x-u)<max(1.4,.16*x) and abs(y-w)<(.95 if t=='vehicle' else .42)
                   for t,u,w in taken):continue
            wx=px+c*x-b*y
            wy=py+b*x+c*y
            candidates=[]
            for key,f in self.filters.items():
                if key in used or f.kind!=kind:continue
                dt=.05*(frame-f.frame)
                ex,ey=f.state[0]+dt*f.state[1]
                dist=math.hypot(ex-wx,ey-wy)
                if dist<1+.07*x+3*dt:candidates.append((dist,key))
            if candidates:
                _,key=min(candidates)
            elif score>=.48:
                self.uid+=1
                key='rgb_'+str(self.uid)
                self.filters[key]=MotionFilter()
            else:continue
            taken.append((kind,x,y))
            used.add(key)
            f=self.filters[key]
            a=dict(id=key,x=wx,y=wy,kind=kind,visible=True,score=score,age_ms=0,std_m=.5+.04*x)
            out=f.update(frame,a)
            # Keep radar in shadow until sign, timing, angular ambiguity and bias pass checks.
            samples=[vel for u,w,vel in radar if abs(u-x)<max(2.,x*.15) and abs(w-y)<1.1]
            if len(samples)>=3:
                self.matches.append(dict(id=key,n=len(samples),radial=float(np.median(samples)),
                    visual=((out['vx']*c+out['vy']*b-speed)*x+(-out['vx']*b+out['vy']*c)*y)/math.hypot(x,y)))
                m=self.matches[-1]
                m['shadow_velocity'],m['accepted']=radial_fusion(m['visual'],m['radial'])
        self.filters=dict(sorted(self.filters.items(),key=lambda p:-p[1].frame))

    def actors(self,now):
        return [dict(f.output,age_ms=(now-f.frame)*50) for f in self.filters.values() if 0<=now-f.frame<=6]


class Clearance:
    """Only replace the release condition. Preserve every instantaneous raw speed cap."""
    def __init__(self):
        self.good=0
        self.last=-1
        self.hold=False

    def update(self,frame,fresh,limit,speed,state,hits,closing):
        if not fresh:
            self.good=0
            return 0.
        if speed<1.25 and limit<.55:self.hold=True
        if frame>self.last:
            self.last=frame
            side=bool(state and state[2] in (3,6,8) and abs(state[1])>2.5 and
                      state[0]>10 and hits>=6 and abs(closing)<.45)
            good=limit>2.2 or (side and limit>1.5)
            self.good=self.good+1 if self.hold and good else 0
            if self.good>=8:
                self.hold=False
                self.good=0
        return 0. if self.hold else limit


def radial_fusion(visual,radar):
    """Only publish a shadow estimate for co-located, time-aligned observations."""
    if not math.isfinite(visual):
        raise ValueError('invalid vision velocity')
    if not math.isfinite(radar) or abs(radar)>35 or abs(visual-radar)>=2:
        return visual,False
    return .3*visual+.7*radar,True
