"""Simulator-independent SI motion requests."""
import math


def request(speed,acceleration,steer,jerk=4.,steer_speed=.65):
    values=(speed,acceleration,steer,jerk,steer_speed)
    if not all(math.isfinite(x) for x in values) or not (
        0<=speed<=50/3.6+1e-5 and -6.500001<=acceleration<=3.500001 and
        abs(steer)<=.550001 and 0<jerk<=4.000001 and 0<steer_speed<=.650001):
        raise ValueError('VCU envelope')
    return dict(speed=float(speed),acceleration=min(3.5,max(-6.5,float(acceleration))),
                steer=float(steer),jerk=float(jerk),steer_speed=float(steer_speed))


def plan_request(speed,pred,steer,target):
    """One-second QP velocity, peak acceleration envelope and bounded steer rate."""
    if not (math.isfinite(speed) and speed>=0 and math.isfinite(target) and 0<target<=50/3.6
            and len(pred)==20 and all(math.isfinite(x) and -6.500001<=x<=3.500001 for x in pred)):
        raise ValueError('invalid MPC prediction')
    goal=min(target,max(0.,speed+.05*sum(pred)))
    bound=max(pred) if goal>=speed else min(pred)
    return request(goal,bound,steer)
