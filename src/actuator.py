"""Signed pedal control for the simulated MKZ. Calibration is ratio-specific."""
import math
from dynamics import sat, inverse

class Servo:
    def __init__(self):
        self.ref=self.u=self.i=self.ema=0.
        self.gear=None
        self.mask=0
        self.slack=0.
        self.recovery=False

    def reset_pi(self):
        self.i=0.
        self.mask=3

    def step(self,v,a,gear,want,pitch,emergency=False,hold=False,smooth=True,adaptive=True):
        if not all(map(math.isfinite,(v,a,want,pitch))):raise ValueError("telemetry")
        self.slack=max(0.,a-3.5,-6.5-a)
        if gear!=self.gear:
            self.reset_pi()
            self.gear=gear
        if emergency:
            self.reset_pi()
            self.ref=a
            self.recovery=True
            self.u=-.95
            return self.u
        if hold and abs(v)<.1:
            self.reset_pi()
            self.ref=0.
            self.u=-.2
            return self.u
        if self.recovery:
            self.ref=a
            self.recovery=False
        err=self.ref-a
        self.ema=.75*self.ema+.25*err
        if self.mask:self.mask-=1
        elif adaptive and abs(self.u)<.8 and abs(err)<.8 and not self.slack:
            self.i=sat(self.i+.0025*self.ema,-.035,.035)
        if not adaptive:self.i=0.
        # The measured state is unaltered. A slack on a0 costs slack² and never relaxes future limits.
        req=sat(want,-6.5,3.5)
        # Unload torque ahead of the static-friction transition. Emergency returned above.
        if smooth and 0<=v<1.1 and req<0:
            req=max(req,-.7*v*v-.10)
        rate=.05*(5 if req>=self.ref else (10 if req<-2 else 5))
        if smooth:req=self.ref+sat(req-self.ref,-rate,rate)
        self.ref=req
        req+=9.81*math.sin(math.radians(pitch))
        if adaptive and not self.mask:req+=.08*self.ema
        coast=-.227*max(0.,v)-.04
        if req<coast:
            u=inverse('brake',req,max(2.,v)) if v>=2 else (req-coast)/4.5
        elif v<2:
            u=(req-coast)/3.25
        else:
            min_a=inverse('gas',-10.,v)
            u=inverse('gas',req,v)
            if u==min_a:
                u*=sat((req-coast)/(.65+.08*v),0,1)
        u=sat(u+self.i,-1,1)
        if abs(u)<.012:u=0.
        if smooth:u=self.u+sat(u-self.u,-.14,.14)
        self.u=u
        return u
