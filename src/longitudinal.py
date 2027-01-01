"""M27/M14-B tracking QP for the single M11 reference. SI units and FP64."""
import numpy as np
import casadi as ca

def projected_arc(path):
    """Signed first segment prevents counting a passed waypoint as future travel."""
    xy=np.asarray(path)[:,:2]
    segments=np.linalg.norm(np.diff(np.vstack(([0.,0.],xy)),axis=0),axis=1)
    if xy[0,0]<0:
        segments[0]*=-1
    return np.maximum(0.,np.cumsum(segments))


COMFORT=2.        # m/s2, planned deceleration to a held lamp
RESERVE=1.        # s, covers the lag of the tracker behind its reference
REST=2.           # m, aim point before the stop position. The tracker comes to rest about .8 m beyond it.

def stop_speed(gap):
    """Fastest speed that still stops in comfort within `gap`, after the reserve time."""
    return COMFORT*((RESERVE**2+2*max(0.,gap-REST)/COMFORT)**.5-RESERVE)

def stop_arc(gap,times,speed):
    """Distance covered by `times` when slowing for a stop at `gap` from at most `speed`."""
    s,arc=0.,[0.]
    for _ in range(int(round(times[-1]/.05))):
        s+=.05*min(speed,stop_speed(gap-s))
        arc.append(s)
    return np.interp(times,.05*np.arange(len(arc)),arc)


class Longitudinal:
    def __init__(self,n=20):
        self.n=n
        self.dt=.05
        self.t=np.arange(1,n+1)*self.dt
        self.dv=self.dt*np.tril(np.ones((n,n)))
        self.ds=self.dt*(self.dv-.5*self.dt*np.eye(n))@np.tril(np.ones((n,n)))
        self.diff=np.eye(n)-np.eye(n,k=-1)
        self.constraints=np.vstack((self.diff,self.dv))
        self.h=self.ds.T@self.ds+.15*self.dv.T@self.dv+.01*self.diff.T@self.diff+.0001*np.eye(n)
        # Acceleration regularization around a least-squares inverse of the
        # selected 4 s arc, instead of a zero prior. This removes the receding
        # "always start later" degeneracy without commanding an independent speed.
        self.penalty=1.
        self.h+=self.penalty*np.eye(self.n)
        self.qp=ca.conic('path_tracker','daqp',dict(h=ca.DM(self.h).sparsity(),a=ca.DM(self.constraints).sparsity()),
            dict(error_on_fail=False))
        self.prev=None

    def track(self,path,v,a,gap,lead,*,radius=1.,times=None,limit=None,stop=None):
        if not 0<radius<=1:raise ValueError("combined envelope")
        if np.shape(path)!=(8,3) or not np.isfinite(path).all() or not np.isfinite([v,a,gap,lead]).all():
            raise ValueError('invalid longitudinal reference')
        knots=np.arange(9)*.5 if times is None else np.r_[0.,times]
        if knots.shape!=(9,) or not np.isfinite(knots).all() or min(np.diff(knots))<=0 or knots[-1]<self.t[-1]:raise ValueError("horizon")
        arc=np.cumsum(np.linalg.norm(np.diff(np.vstack(([0.,0.],path[:,:2])),axis=0),axis=1))
        if times is not None:arc=projected_arc(path)
        if limit is not None:
            # Same M11 path, travelled no faster than the nominal speed.
            if not np.isfinite(limit) or limit<=0:raise ValueError('speed limit')
            step=np.diff(np.r_[0.,arc])
            if np.any(step>limit*np.diff(knots)):arc=np.cumsum(np.minimum(step,limit*np.diff(knots)))
        if stop is not None:
            # A held lamp `stop` ahead. Same path, never further along it than a comfortable stop allows.
            arc=np.minimum(arc,stop_arc(stop,knots[1:],np.inf if limit is None else limit))
        target=np.interp(self.t,knots,np.r_[0.,arc])
        desired=np.diff(np.r_[0.,target])/self.dt
        initial=np.r_[a,np.zeros(self.n-1)]
        low=initial-.2
        high=initial+.2
        # Only the initial jerk inequality may be infeasible with a measured violation.
        low[0]=min(low[0],3.5*radius)
        high[0]=max(high[0],-6.5*radius)
        # Ground contact can stop the vehicle sooner than the jerk model. The first
        # admissible acceleration must permit release to zero without reversing.
        if a < 0:
            stop=0.
            for i in range(1,self.n+1):
                stop=min(stop,v/(i*self.dt)+.1*(i-1)) if i>1 else v/self.dt
            high[0]=max(high[0],-stop)
        g=self.ds.T@(v*self.t-target)+.15*self.dv.T@(v-desired)-.01*self.diff.T@initial
        regressor=.5*knots[1:]**2
        reference=regressor@(arc-v*knots[1:])/(regressor@regressor)
        g-=self.penalty*reference
        x0=np.full(self.n,a) if self.prev is None else np.r_[self.prev[1:],self.prev[-1]]
        params=dict(h=self.h,g=g,a=self.constraints,lbx=-6.5*radius,ubx=3.5*radius,
                       lba=np.r_[low,np.full(self.n,-v)],uba=np.r_[high,np.full(self.n,np.inf)],x0=x0)
        result=self.qp(**params)
        self.restarted=False
        if not self.qp.stats()['success'] and self.prev is not None:
            params['x0']=np.full(self.n,a)
            self.restarted=True
            result=self.qp(**params)
        if not self.qp.stats()['success']:raise ValueError('infeasible tracking QP')
        pred=np.array(result['x']).ravel()
        if not np.all(np.isfinite(pred)) or pred.min()< -6.5*radius-1e-6 or pred.max()>3.5*radius+1e-6:raise ValueError('QP output')
        if np.any(self.diff@pred<low-1e-6) or np.any(self.diff@pred>high+1e-6) or min(v+self.dv@pred)<-1e-6:
            raise ValueError('QP constraint')
        remaining=gap+lead*self.t-(v*self.t+self.ds@pred)
        if min(remaining)<.25:raise ValueError('predicted overlap')
        self.prev=pred
        return float(pred[0]),float(min(remaining))
