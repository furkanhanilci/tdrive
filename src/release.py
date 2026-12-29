"""CARLA development controller. No planner or ego write authority."""
import math
from actuator import Servo
from dynamics import sat


class Transfer(Servo):
    """BRK to acceleration servo with a speed-dependent terminal viability bound."""
    def __init__(self):
        super().__init__()
        self.left=0
        self.diag={}
        self.prev_a=None
        self.gain=5.1
        self.residual=0.

    def step(self,v,a,gear,want,pitch,emergency=False,hold=False,smooth=True,adaptive=True):
        if not all(map(math.isfinite,(v,a,want,pitch))):
            raise ValueError('telemetry')
        self.diag={}
        slope=9.81*math.sin(math.radians(pitch))
        coast=-.227*max(0.,v)-.04-slope
        if self.gear!=gear:
            self.mask=3
        if emergency:
            # Independent brake request takes effect on THIS tick. Track realised
            # acceleration and command, including saturation, for the hand-off.
            u=super().step(v,a,gear,want,pitch,True)
            self.ema=0.
            self.left=0
            self.prev_a=a
            self.residual=u-(a-coast)/self.gain
            self.i=sat(self.residual,-.035,.035)
            self.diag=dict(stage='brk',measured=a,tracking=self.residual)
            return u
        if hold:
            self.left=0
            self.prev_a=None
            return super().step(v,a,gear,want,pitch,False,True,smooth,adaptive)
        if self.recovery:
            self.left=30
            self.recovery=False
            self.ref=a
            self.ema=0.
            self.residual=self.u-(a-coast)/self.gain
            self.i=sat(self.residual,-.035,.035)
            self.prev_a=a
        if not self.left or not smooth:
            return super().step(v,a,gear,want,pitch,False,False,smooth,adaptive)
        self.slack=max(0.,a-3.5,-6.5-a)
        self.gear=gear
        self.mask=max(0,self.mask-1)
        # For constant positive jerk j, dv required to unwind braking = a²/(2j).
        # Identify the local slope only on excited samples, away from wheel lock.
        if adaptive and not self.mask and self.u<-.22 and v>1. and abs(a-self.prev_a)<.45:
            observed=(a-coast)/self.u
            if 3.5<observed<7.:
                self.gain=.8*self.gain+.2*observed
        self.prev_a=a
        available=max(.05,v-.62)
        required=max(0.,-a)**2/(2*available)
        # A finite stop may already violate the nominal comfort reachable set.
        # Expose the necessary excess, never mask it or clip measured acceleration.
        jerk=min(9.,max(4.,required)) if want>a else 4.
        # Scalar first-move quadratic penalty about measured state with jerk bounds.
        ideal=(want+.16*a)/1.16
        req=sat(ideal,self.ref-.20,self.ref+.05*jerk)
        req=sat(req,-6.5,3.5)
        old=self.u
        err=self.ref-a
        self.ema=.6*self.ema+.4*err
        if self.left==30:
            self.residual=old-(a-coast)/self.gain
        elif adaptive and not self.mask:
            self.residual=.85*self.residual+.012*self.ema
        else:
            self.residual*=.85
        if req>=coast and old>=-.045:
            self.left=0
            self.i=sat(self.residual,-.035,.035) if adaptive else 0.
            return super().step(v,a,gear,want,pitch,False,False,smooth,adaptive)
        raw=(req-coast)/self.gain+self.residual
        u=sat(raw,max(-1.,old-.06),min(0.,old+jerk*.05/self.gain))
        if abs(u)<.012:u=0.
        self.residual+=.4*(u-raw)
        self.i=sat(self.residual,-.035,.035)
        self.u=u
        self.ref=req
        self.diag=dict(stage='release',step=31-self.left,measured=a,ref=req,gain=self.gain,
                       needed_jerk=required,requested_limit=jerk,tracking=self.residual)
        self.left-=1
        return u

    def handoff(self,v,a,gear,want,pitch,emergency):
        """First tick after test-bench acceleration. Match realised torque at transfer."""
        if emergency or self.u<=0 or self.recovery:
            return self.step(v,a,gear,want,pitch,emergency)
        from actuator import reference
        coast=-.227*v-.04-9.81*math.sin(math.radians(pitch))
        gain=(a-coast)/self.u
        if not math.isfinite(gain) or gain<=0:raise ValueError('unobserved propulsion gain')
        self.gear=gear
        self.mask=3
        self.ref=reference(a,want,v,a)
        self.u=sat(self.u+(self.ref-a)/gain,0.,1.)
        return self.u
