"""Sim-only preview speed envelope. Never relax an upstream speed limit."""
import math
import numpy as np
from .control import Control as Base

def envelope(points):
    samples=[]
    dist=0.
    for x,y,*_ in points:
        if not math.isfinite(x+y):
            raise ValueError('invalid preview')
        if samples:
            dx,dy=x-samples[-1][0],y-samples[-1][1]
            step=math.hypot(dx,dy)
            if step<.25:
                continue
            dist+=step
        samples.append((x,y,dist))
    cap=8.5
    for (x,y,s),(u,v,t),(p,q,h) in zip(samples,samples[1:],samples[2:]):
        k=2*abs((u-x)*(q-y)-(p-x)*(v-y))/max(.001,(t-s)*(h-t)*math.hypot(p-x,q-y))
        if k>.02:
            cap=min(cap,math.sqrt(1.45/k+3*max(0,s-4)))
    return cap

class Preview(Base):
    max_speed=4.8
    def reset(self):
        super().reset()
        self.cap=self.max_speed

    def plan(self,pts,v,a,actors,red,missing):
        points=np.array(pts)[:,:2]
        self.xy=points
        goal=super().plan(pts,v,a,actors,red,missing)
        self.cap=min(self.max_speed,envelope(pts),self.cap+.025)
        goal=min(goal,self.cap)
        self.info.update(goal=goal,preview=self.cap)
        return goal

    def route_cost(self,x,y,speed):
        if self.state not in ("CRUISE","RELEASE") or self.cap>4.7:
            return 0.
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(self.xy,axis=0),axis=1))]
        if len(s)<2 or s[1]<.01:
            return 0.
        offset=-np.dot(self.xy[0],self.xy[1]-self.xy[0])/s[1]
        target=np.cumsum(speed)*.05+offset
        px,py=[np.interp(target,s,z) for z in self.xy.T]
        return 55*np.mean((x-px)**2+(y-py)**2,axis=1)

    def solve(self,ref,snap,v,vy,r,d,a,goal):
        th,st,br=super().solve(ref,snap,v,vy,r,d,a,goal)
        if th>0:
            limit=.38+.085*max(0.,self.info["target"]-v)
            th=min(th,.29 if v<.05 else limit,max(0,self.pedal)+.028)
        return th,st,br

class Calibrated(Preview):
    """Inverse front axle map measured on the positive lock sweep."""
    def __init__(self):
        from .control import ROOT
        import json
        super().__init__()
        samples=np.array(json.loads((ROOT/'outputs/v2/steer_sweep.json').read_text()))
        self.inputs=np.r_[0,np.unique(samples[:,2])]
        self.knots=np.unique(samples[:,1])
        self.angles=np.array([[0.]+[float(np.median(samples[(samples[:,0]==1)&
            (samples[:,1]==v)&(samples[:,2]==u),4])) for u in self.inputs[1:]] for v in self.knots])
        if self.angles.shape!=(3,12) or not np.all(np.diff(self.angles,axis=1)>0):
            raise ValueError('steering calibration')

    def inverse(self,angle,v):
        if not math.isfinite(angle+v) or abs(angle)>.55:
            raise ValueError('steering range')
        values=[np.interp(abs(angle),table,self.inputs) for table in self.angles]
        return -math.copysign(np.interp(v,self.knots,values),angle)

    def solve(self,ref,snap,v,vy,r,d,a,goal):
        th,st,br=super().solve(ref,snap,v,vy,r,d,a,goal)
        if v<=5:
            st=self.inverse(self.info['delta'],v)
        return th,st,br

    def reset(self):
        super().reset()
        self.queue_hold=False

    def plan(self,pts,v,a,actors,red,missing):
        goal=super().plan(pts,v,a,actors,red,missing)
        # Stop creeping behind nearly stationary traffic. Never release
        # a red-light, visibility or upstream stop through this latch.
        nearby=any(t['kind']=='vehicle' and 0<t['x'] and abs(t['y'])<3.4
                   and t['x']-t['envelope_m']<(10.5 if self.queue_hold else 9.)
                   and abs(t['vx'])<(.5 if self.queue_hold else .2)
                   for t in actors if t['visible'] and t['age_ms']<=500)
        self.queue_hold=nearby and (self.queue_hold or (v<1.2 and self.info['limit']<.55))
        if self.queue_hold and self.state in ('FOLLOW','CRUISE','RELEASE'):
            self.state='HOLD'
            self.clear=0
            self.info.update(behavior='HOLD',goal=0.,queue_hold=True)
            return 0.
        return goal

class SpeedTrial(Calibrated):
    """Closed-course test only. The 8.5 m/s supervisor ceiling stays in force."""
    max_speed=25/3.6
