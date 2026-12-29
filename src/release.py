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

    def _proposal(self,v,a,gear,want,pitch,emergency=False,hold=False,smooth=True,adaptive=True):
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

    @staticmethod
    def project(a,want):
        # Infeasible initial state: hard physical reference takes priority.
        # Record the excess jerk explicitly. Never rewrite the observation.
        return sat(sat(want,a-.20,a+.20),-6.5,3.5)

    def step(self,v,a,gear,want,pitch,emergency=False,hold=False,smooth=True,adaptive=True):
        previous=self.u
        proposed=self._proposal(v,a,gear,want,pitch,emergency,hold,smooth,adaptive)
        if emergency or not smooth:return proposed
        coast=-.227*max(0.,v)-.04-9.81*math.sin(math.radians(pitch))
        stationary=hold and v<.1
        if not stationary and v<1. and want<-.4:
            # Reference release from v^2 dynamics. No fixed roll-out reserve at a requested stop.
            self.ref=max(want,-min(1.1, .17+3.4*max(0.,v-.49),math.sqrt(1.4*v)))
            if v<.015: self.ref=0.
            proposed=min(0.,(self.ref-coast)/self.gain)
            self.diag['terminal']=True
        self.ref=self.project(a,self.ref)
        # Local incremental pedal model. Slew away from the last applied value.
        slope=self.gain if previous<0 or proposed<0 else (3.25 if v<2 else 6.5)
        # Reachability reserve in the last braking interval. Keep the projected
        # acceleration bound and allow up to 0.06 brake travel per update on release.
        step=.06 if self.diag.get('stage')=='release' and proposed>previous else .20/slope
        if stationary:
            # Static brake hold has no positive traction request.
            self.u=sat(proposed,previous-step,previous+step)
        elif previous<=0 and proposed<=0 and v<1. and self.diag.get("stage")!="release":
            target=min(0.,(self.ref-coast)/slope)
            if v<.47:target=0.
            self.u=sat(target,previous-step,previous+step)
        else:
            self.u=sat(proposed,previous-step,previous+step)
        self.u=sat(self.u,-1.,1.)
        self.diag.update(measured=a,projected=self.ref,jerk_slack=max(0.,abs(self.ref-a)*20-4.),
                         pedal_change=self.u-previous)
        if adaptive and not self.mask and proposed!=self.u:
            self.i=sat(self.i+.1*(self.u-proposed),-.035,.035)
        return self.u

    def handoff(self,v,a,gear,want,pitch,emergency):
        """First tick from measured pedal and acceleration, never from a zero state."""
        if not all(map(math.isfinite,(v,a,want,pitch,self.u))):raise ValueError('telemetry')
        if emergency or self.u<=0 or self.recovery:
            return self.step(v,a,gear,want,pitch,emergency)
        coast=-.227*v-.04-9.81*math.sin(math.radians(pitch))
        gain=(a-coast)/self.u
        if gain<=0:gain=6.5
        self.gear=gear
        self.mask=3
        self.ref=self.project(a,want)
        self.u=sat(self.u+sat((self.ref-a)/gain,-.20/gain,.20/gain),0.,1.)
        self.diag=dict(measured=a,projected=self.ref,jerk_slack=max(0.,abs(self.ref-a)*20-4.))
        return self.u

def identify_pedal(v,a,gear,last):
    """Automatic gearbox bench approach only. Closed-loop torque identification, not an ego policy."""
    if not all(map(math.isfinite,(v,a,last))):raise ValueError('bench telemetry')
    # Start with the observed effective propulsion gain, including rolling drag.
    coast=-.227*v-.04
    gain=sat((a-coast)/max(last,.01),3.,20.)
    desired=2.65
    error=desired-a
    if gear<=0:
        # No engine gain measurement until the transmission engages.
        if v<.01:return sat(last+.20/6.5,0.,1.)
        # In the clutch gap the throttle cannot meter the stored engine torque.
        # Compensate predicted forward impulse, never request both pedals.
        if v<1.:return -.4
        if last<0 or last>.5:return -min(1.,(7.8-desired)/5.1)
        return 0.
    if (gear==1 and v>=6.98 or gear==2 and v>=10.57) and last>.5 and a<2.55:return -.60
    if last<0 and v>3.:return (desired-coast)/10.
    if last<-.3 and v<1.:return -.11
    if last<0 and v<1.:return 0.
    return sat(last+sat(.55*error/gain,-.20/gain,.20/gain),0.,1.)
