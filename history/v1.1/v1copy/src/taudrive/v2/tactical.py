"""CARLA research profile. Receding horizon longitudinal governor before M07."""
import numpy as np
from .preview import Calibrated


class SpeedQP:
    """Condensed jerk inputs, piecewise constant over 15 x 200 ms intervals."""
    def __init__(self):
        import casadi as ca
        h=.2
        n=15
        self.t=np.arange(1,n+1)*h
        self.A=h*np.tril(np.ones((n,n)))
        self.V=self.A@self.A-h*self.A/2
        self.S=self.A@self.V-h*self.V/2-h*h*self.A/12
        self.C=np.vstack([self.A,self.V,self.S])
        self.H=self.V.T@self.V+.08*self.A.T@self.A+.025*np.eye(n)
        self.q=ca.conic('traffic','qrqp',
            {'h':ca.DM(self.H).sparsity(),'a':ca.DM(self.C).sparsity()},
            {'print_header':False,'print_iter':False,'print_info':False,
             'max_iter':40,'error_on_fail':False})

    def solve(self,v,a,goal,bound):
        vel=v+a*self.t
        pos=v*self.t+.5*a*self.t**2
        g=self.V.T@(vel-goal)+.08*self.A.sum(0)*a
        lo=np.r_[np.full(15,-6.5-a),-vel,np.full(15,-np.inf)]
        hi=np.r_[np.full(15,3.5-a),np.full(15,8.5)-vel,bound-pos]
        sol=self.q(h=self.H,g=g,a=self.C,lba=lo,uba=hi,lbx=-6.,ubx=6.)
        j=np.array(sol['x']).ravel()
        y=self.C@j
        if (not self.q.stats()['success'] or not np.isfinite(y).all() or
            max(abs(j))>6.0001 or np.any(y<lo-1e-5) or np.any(y>hi+1e-5)):
            return None
        return vel+self.V@j


class Tactical(Calibrated):
    def __init__(self):
        self.qp=SpeedQP()
        super().__init__()

    def reset(self):
        super().reset()
        self.wait=False
        self.option='HOLD'
        self.releasing=False

    def plan(self,pts,v,a,actors,red,missing):
        prior=super().plan(pts,v,a,actors,red,missing)
        goal=min(prior, max(0.,pts[0][2]))
        times=self.qp.t
        bound=np.full(len(times),np.inf)
        risk='none'
        for tr in actors:
            x,y=tr['x'],tr['y']
            if not 0<x<45:continue
            cross=np.abs(y+times*tr['vy']) < 2.1+tr['envelope_m']+.25*times
            if not cross.any():continue
            # Reachable branch with a braking lead and an unobserved lateral entry.
            lead=max(0.,tr['vx'])
            dt=np.minimum(times,lead/5)
            safe=x-5.5-tr['envelope_m']+lead*dt-2.5*dt**2
            if abs(y)>2.1:
                safe=np.minimum(safe,x-5.5-tr['envelope_m'])
                risk='occlusion'
            elif risk!='occlusion':
                risk='lead'
            bound=np.minimum(bound,np.where(cross,safe,np.inf))
        status='idle'
        # At rest a negative acceleration observation can make v>=0 infeasible
        # before the first knot. Use the calibrated launch and braking branch.
        if goal>0 and v<1.2:
            status='launch'
        elif goal>0 and np.isfinite(bound).any():
            profile=self.qp.solve(v,a,goal,bound) if -6.5<=a<=3.5 else None
            status='feasible' if profile is not None else 'blocked'
            goal=min(goal,max(0.,float(profile[7]))) if profile is not None else 0.
        if goal<=.01:
            self.wait=True
            self.option='HOLD' if not missing else 'SENSOR_DEGRADED'
        elif self.wait and v<.5:
            self.option='RESUME'
        else:
            self.wait=False
            self.option='CREEP' if risk=='occlusion' else 'FOLLOW' if actors else 'CRUISE'
        self.info.update(option=self.option,qp=status,risk=risk,upstream=pts[0][2],planned=goal,
                         stop_branch_m=float(min(bound)) if np.isfinite(bound).any() else None)
        return goal

    def solve(self,ref,snap,v,vy,r,d,a,goal):
        th,st,br=super().solve(ref,snap,v,vy,r,d,a,goal)
        # Remain below the calibrated throttle. Do not change braking or validation.
        if v<.12:self.releasing=True
        if v>.85:self.releasing=False
        if self.releasing and th>0:
            th=min(th,.36,max(0,self.pedal)+.028)
        self.info.update(launch=self.releasing,throttle_cap=th)
        return th,st,br
