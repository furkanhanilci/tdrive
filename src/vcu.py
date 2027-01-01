"""Simulator-independent SI motion requests."""
import math

FASTEST=60/3.6     # m/s. The nominal target is lower, see ceiling() of the follower.


def request(speed,acceleration,steer,jerk=4.,steer_speed=.65):
    values=(speed,acceleration,steer,jerk,steer_speed)
    if not all(math.isfinite(x) for x in values) or not (
        0<=speed<=FASTEST+1e-5 and -6.500001<=acceleration<=3.500001 and
        abs(steer)<=.550001 and 0<jerk<=4.000001 and 0<steer_speed<=.650001):
        raise ValueError('VCU envelope')
    return dict(speed=float(speed),acceleration=min(3.5,max(-6.5,float(acceleration))),
                steer=float(steer),jerk=float(jerk),steer_speed=float(steer_speed))


def plan_request(speed,pred,steer,target):
    """One-second QP velocity, peak acceleration envelope and bounded steer rate."""
    if not (math.isfinite(speed) and speed>=0 and math.isfinite(target) and 0<target<=FASTEST
            and len(pred)==20 and all(math.isfinite(x) and -6.500001<=x<=3.500001 for x in pred)):
        raise ValueError('invalid MPC prediction')
    goal=min(target,max(0.,speed+.05*sum(pred)))
    bound=max(pred) if goal>=speed else min(pred)
    return request(goal,bound,steer)


def project_path(path,origin,current,age):
    """Re-express remaining M11 knots in current CARLA body axes. No extrapolation."""
    import numpy as np
    from vision import to_body,to_world
    path=np.asarray(path,float)
    if path.shape!=(8,3) or not np.isfinite(path).all() or not 0<=age<2.4:
        raise ValueError('invalid path or STALE_DROP')
    times=np.arange(1,9)*.5
    future=np.linspace(0.,4.-age,9)[1:]
    a=np.interp(future+age,np.r_[0.,times],np.r_[0.,path[:,0]])
    b=np.interp(future+age,np.r_[0.,times],np.r_[0.,path[:,1]])
    x,y=to_body(current,*to_world(origin,a,b))
    heading=np.interp(future+age,times,np.unwrap(path[:,2]))+origin[2]-current[2]
    return np.c_[x,y,heading],future
