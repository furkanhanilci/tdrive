"""Explicit experiment interventions. No implicit switch on data loss or timeout."""
import numpy as np
from dynamics import sat,local_path
from vcu import plan_request

ARMS=('full','no_m26','no_bev','no_gru','no_m24','no_m35','no_m24_m35','no_m03','no_m06','rb1','rb2')


def configure(agent,arm):
    import torch
    if arm not in ARMS or arm.startswith('rb'):
        raise ValueError(arm)
    head=agent.net.logit_head
    if arm in ('no_m24','no_m24_m35'):
        head.audit_remove='manager'
    if arm in ('no_m35','no_m24_m35'):
        head.adapter.router.register_forward_hook(lambda m,x,y:torch.zeros_like(y))
    if arm=='no_gru':
        agent.net.gru.register_forward_hook(lambda m,x,y:tuple(torch.zeros_like(t) for t in y))


def semantic(arm,p,h,blind,tracks,text):
    from astra_policy import semantic_risk
    from intent_json import parse,combine
    if arm not in ('no_m03','no_m06'):
        return semantic_risk(p,h,blind,tracks,text)
    h=np.asarray(h,float)
    if h.shape!=(5,6) or not np.isfinite(h).all() or not np.allclose(h.sum(-1),1):
        raise ValueError('M05 horizons')
    student=float(h[:,2:].sum(1).mean())
    if arm=='no_m03':
        ped=any(t['kind']=='pedestrian' and 0<t['x']<22 and abs(t['y'])<5.5 for t in tracks)
        return ('GEOMETRY_ONLY',1.) if blind or ped else ('M05_ONLY',student)
    return 'UNVERIFIED',(student+sum(p[i] for i in (1,3,4))+combine(p,parse(text)))/3


class Reference:
    """Only instantiated for explicit reference arms."""
    def __init__(self,arm):
        if arm not in ('rb1','rb2'):
            raise ValueError(arm)
        self.arm=arm
        self.integral=0.
        self.error=None

    def command(self,episode,road,v,a,gear,pitch,vy,r,gap,lead,target,curve=None):
        lane=local_path(road if curve is None else curve,[0.,0.,0.])
        closing=max(0.,v-lead)
        ttc=gap/max(closing,1e-6)
        err=target-v
        # Same headway envelope for both comparison arms.
        follow=1.2*(gap-2.-1.4*v)-1.6*closing
        if self.arm=='rb1':
            derivative=0 if self.error is None else (err-self.error)/.05
            self.error=err
            request=.85*err+.08*self.integral+.09*derivative
            if -6.5<request<min(3.5,follow):
                self.integral=sat(self.integral+err*.05,-8,8)
            want=sat(min(request,follow),-6.5,3.5)
        else:
            knots=np.arange(1,9)*.5
            acc=sat(min(err,follow),-6.5,3.5)
            t=np.minimum(knots,-v/acc) if acc<0 else knots
            x=v*t+.5*acc*t*t
            y=np.interp(x,*road.T)
            yaw=np.interp(x,road[:,0],np.arctan(np.gradient(road[:,1],road[:,0])))
            plan=np.c_[x,y,yaw]
            if curve is not None:
                from junction import along
                plan=along(curve,x)
            want,_=episode.lon.track(plan,v,a,gap,lead)
        steer,episode.delta=episode.lat.command(lane,v,vy,r,episode.delta,want,self.arm=='rb1')
        pred=episode.lon.prev if self.arm=='rb2' else np.full(20,want)
        return plan_request(v,pred,episode.delta,target),want,ttc
