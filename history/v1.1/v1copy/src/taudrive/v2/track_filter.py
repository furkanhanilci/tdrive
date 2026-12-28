"""Causal world-frame constant-velocity filter for a single visual track."""
import math
import numpy as np

class MotionFilter:
    def __init__(self):
        self.frame=None
        self.kind=None

    def update(self,frame,actor):
        if frame==self.frame:return dict(self.output,age_ms=actor['age_ms'])
        if self.frame is not None and frame<self.frame:raise ValueError('out of order measurement')
        z=np.array([actor['x'],actor['y']],float)
        if not np.isfinite(z).all():raise ValueError('invalid position')
        dt=0. if self.frame is None else .05*(frame-self.frame)
        sigma=float(actor['std_m'])
        if not .1<=sigma<=5:raise ValueError('invalid sigma')
        if dt>.4 or dt==0 or self.kind!=actor['kind'] or np.linalg.norm(z-self.state[0])>5.:
            self.state=np.stack([z,np.zeros(2)])
            self.cov=np.diag([sigma**2,9.])
        else:
            f=np.array([[1.,dt],[0.,1.]])
            drive=np.array([.5*dt**2,dt])
            estimate=f@self.state
            p=f@self.cov@f.T+9*np.outer(drive,drive)
            gain=p[:,0]/(p[0,0]+sigma**2)
            self.state=estimate+np.outer(gain,z-estimate[0])
            h=np.eye(2)-np.outer(gain,[1.,0.])
            self.cov=h@p@h.T+sigma**2*np.outer(gain,gain)
        self.kind=actor['kind']
        self.frame=frame
        self.output=dict(actor,x=float(self.state[0,0]),y=float(self.state[0,1]),
                         vx=float(self.state[1,0]),vy=float(self.state[1,1]),
                         std_m=max(sigma,math.sqrt(self.cov[0,0])))
        return dict(self.output)
