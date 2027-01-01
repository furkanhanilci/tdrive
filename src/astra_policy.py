"""CPU planning integration. Explicit simulation clock, no motor or simulator handle."""
from pathlib import Path
import hashlib,struct
from dataclasses import dataclass
import numpy as np
import torch

ROOT=Path(__file__).resolve().parents[1]
from policy_core.ppo_cvar import HybridRiskPolicy,HybridPPOConfig
from policy_core.residual import Profile as Residual

@dataclass(frozen=True)
class Evidence:
    gen_id:int
    source_ms:int
    ttl_ms:int
    def check(self,generation,now_ms):
        if any(type(k)!=int or k<0 for k in (generation,now_ms,self.gen_id,self.source_ms,self.ttl_ms)):
            raise ValueError('bad clock')
        if self.gen_id!=generation or not 0<=now_ms-self.source_ms<self.ttl_ms:
            raise ValueError('STALE_DROP')

def semantic_risk(scores,horizons,blind,tracks,semantic_json=None):
    from intent_json import parse,combine
    extra=combine(scores,parse(semantic_json)) if semantic_json is not None else None
    """Distinct M03 and M05 vocabularies. This is an uncalibrated hypothesis."""
    p=np.asarray(scores,float)
    h=np.asarray(horizons,float)
    if p.shape!=(6,) or h.shape!=(5,6):raise ValueError('semantic shape')
    for a in [p,h]:
        if not np.isfinite(a).all() or (a<0).any() or not np.allclose(a.sum(-1),1):raise ValueError('probabilities')
    ped=any(o['kind']=='pedestrian' and 0<o['x']<22 and abs(o['y'])<5.5 for o in tracks)
    claim=int(p.argmax())
    if semantic_json is not None:
        fields=parse(semantic_json)
        if claim!=('clear','occlusion','queue','crossing','merge','signal').index(fields['event']):raise ValueError('semantic disagreement')
        stationary=any(0<o['x']<50 and abs(o['y'])<1.8 and o.get('radial') is not None and abs(o['vx'])<.5 for o in tracks)
        if stationary and (claim==0 or fields['lead'] in ('moving','absent')):return 'CONFLICT',1.
    if extra is not None and (blind or ped) and (parse(semantic_json)['risk']=='low' or parse(semantic_json)['intent']=='pass'):return 'CONFLICT',1.
    if claim==0 and (blind or ped):return 'CONFLICT',1.
    matched=(claim==1 and blind) or (claim==3 and ped)
    # M05 rows 0..4 are ordered semantic horizons, not M03 prompts.
    risk=float(.5*(p[1]+p[3]+p[4])+.5*np.mean(h[:,2:].sum(1)))
    return ('VERIFIED' if matched else 'HIGH_UNCERTAINTY',risk if extra is None else (2*risk+extra)/3)

def geometry(v,road,risk):
    # Independent geometric family for pool testing. Longitudinal motion along
    # the currently observed lane, full stop integration without reversing.
    # Paths start at the car with its heading and merge into that lane.
    slope=np.gradient(road[:,1],road[:,0])
    offset,angle=np.interp(0.,*road.T),np.interp(0.,road[:,0],slope)
    merge=max(8.,3*v)
    t=.5*np.arange(1,9)
    result=[]
    for a in (2.,0.,-1.,-2.-risk,-4.-risk,-6.5):
        ts=np.minimum(t,v/-a) if a<0 else t
        x=v*ts+.5*a*ts**2
        s=np.minimum(x/merge,1.)
        left,rate=1-s*s*(3-2*s),-6*s*(1-s)/merge
        gap=offset+angle*x
        y=np.interp(x,*road.T)-gap*left
        yaw=np.arctan(np.interp(x,road[:,0],slope)-angle*left-gap*rate)
        result.append(np.c_[x,y,yaw])
    return result

def features(paths,v,actors,step,legacy=False):
    # Preserve the checkpoint's original 10 + 2x6 input order. No truth features.
    front,left,right,near,vru=40.,20.,20.,0,0.
    for actor in actors:
        x,y=actor['x'],-actor['y']
        d=np.hypot(x,y)
        near+=int(d<18)
        if actor['kind']=='pedestrian' or actor.get('label')==2:
            if -2<=x<=20 and abs(y)<=5:vru=max(vru,1-d/20)
        if .5<=x<=40 and abs(y)<=2.3:front=min(front,x)
        elif 0<=x<=25 and 2<y<=6:left=min(left,d)
        elif 0<=x<=25 and -6<=y< -2:right=min(right,d)
    speed=min(1.,v/15)
    matrix=[]
    for a in paths:
        mean=max(0.,a[3,0]/2)
        lat=-a[3,1]
        side=left if lat>0 else (right if lat<0 else min(left,right))
        ratio=mean/(v if v>.5 else 2.5)
        # Interpolate the six brake labels from the original PPO training profiles.
        brake=float(mean<v-.5) if legacy else np.interp(ratio,[.20,.55,.75,1.],[.8,.4,.2,0.])
        matrix.append([mean/15,lat/2,np.clip((front-2*mean)/25,0,1),vru,brake,
                       min(1.,side/15),speed,min(1.,near/12),mean/(v if v>.5 else 2.5),float(front<15)])
    claims=[[float(front<18),1-min(1.,front/30),vru,speed,(step%12)/12,1.],
            [float(left<8),float(right<8),min(1.,near/10),0.,0.,.5]]
    return [torch.as_tensor(np.array([x]),dtype=torch.float32) for x in (matrix,claims)]

@dataclass(frozen=True)
class Selection:
    generation:int
    producer:str
    index:int
    points:bytes
    action:tuple
    @property
    def digest(self):
        return hashlib.sha256(self.producer.encode()+struct.pack('<QQ8d',self.generation,self.index,*self.action)+self.points).hexdigest()
    def raw(self):
        return np.frombuffer(self.points,dtype='<f8').reshape(8,3)

def refine(selected):
    if not isinstance(selected,Selection):raise TypeError('M11 receipt required')
    path,action=selected.raw(),selected.action
    # Four native M12 knots. Integrate the longitudinal correction and invert
    # NAVSIM left-positive lateral residuals before projecting to CARLA.
    profile=Residual(tuple(action),0.,4.)
    delta=np.array([profile.evaluate(i*.25)[:2] for i in range(17)])
    arc=np.cumsum((delta[:-2:2,0]+4*delta[1::2,0]+delta[2::2,0])/12)
    lateral=-delta[2::2,1]
    p=path.copy()
    c,s=np.cos(p[:,2]),np.sin(p[:,2])
    p[:,0]+=arc*c-lateral*s
    p[:,1]+=arc*s+lateral*c
    d=np.diff(np.vstack(([0.,0.],p[:,:2])),axis=0)
    p[:,2]=np.where(np.linalg.norm(d,axis=1)>1e-4,np.arctan2(d[:,1],d[:,0]),p[:,2])
    return p

class Selector:
    def __init__(self,adapted=False):
        ck=torch.load(ROOT/'.local/runtime/outputs/checkpoints/m11_cvar_ppo_navsim.pt',map_location='cpu',weights_only=True)
        self.net=HybridRiskPolicy(HybridPPOConfig(**ck['cfg'])).cpu().float().eval()
        self.net.load_state_dict(ck['best_state_dict'],strict=True)
        self.adapted=adapted
        if adapted:
            from options_head import ContextualLogit
            self.net.logit_head=ContextualLogit(self.net.logit_head)
        self.hidden=None
        self.last=-1
        self.step=0

    @torch.inference_mode()
    def select(self,packets,generation,now_ms,v,tracks,feedback,valid,guardian,world=None,diagnose=False,legacy=False,bev=None):
        if generation<=self.last:raise ValueError('duplicate decision')
        if set(packets)!={'flow','dit','geo'}:raise ValueError('incomplete producers')
        rows=[]
        for tag,(stamp,pool) in packets.items():
            stamp.check(generation,now_ms)
            pool=np.asarray(pool,float)
            if pool.shape!=(6,8,3) or not np.isfinite(pool).all():raise ValueError('invalid pool')
            rows.extend((tag,i,p) for i,p in enumerate(pool))
        # Reduce fixed producer-order bias on equal logits.
        order=np.random.default_rng(generation).permutation(len(rows))
        rows=[rows[i] for i in order]
        x,claims=features([r[2] for r in rows],v,tracks,self.step,legacy)
        fb=torch.tensor([feedback],dtype=torch.float32)
        if fb.shape!=(1,2) or not all(torch.isfinite(k).all() for k in (x,claims,fb)):raise ValueError('M11 input')
        mask=torch.tensor([[bool(valid(p)) for _,_,p in rows]],dtype=torch.bool)
        if self.adapted:
            self.net.logit_head.family=torch.tensor([[('flow','dit','geo').index(r[0]) for r in rows]])
        base=mask.clone()
        original=x.clone()
        self.diagnostics=None
        self.world_veto=[]
        if bev is not None:
            for j,(tag,i,_) in enumerate(rows):
                x[0,j,5]*=1.-max(bev[6*('flow','dit','geo').index(tag)+i][:4])
        if world is not None:
            for j,(tag,i,_) in enumerate(rows):
                # Expected unobstructed fraction of projected 2s clearance.
                if not legacy:x[0,j,2]*=float(1.-max(world[tag,i][:4]))
                if max(world[tag,i])>=.5:
                    mask[0,j]=False
                    self.world_veto.append([tag,i])
        if diagnose:
            from scoring import audit
            self.diagnostics=audit(self.net,rows,x,mask,claims,fb,self.hidden,world,base,original)
        events=[]
        self.last=generation
        while mask.any():
            out=self.net.act(x,mask,claims,fb,self.hidden,deterministic=True)
            idx=int(out['j'].item())
            if idx<0 or not mask[0,idx] or not all(torch.isfinite(k).all() for k in out.values()):raise RuntimeError('M11 output')
            tag,i,path=rows[idx]
            receipt=Selection(generation,tag,i,path.astype('<f8').tobytes(),tuple(out['action'][0].tolist()))
            after=refine(receipt)
            original=receipt.raw()
            # A single positive scale preserves relative knot signs and the selected manoeuvre.
            # Evaluate displacement over the complete horizon, never just action[0].
            offset=after[:,:2]-original[:,:2]
            mse=float(np.square(offset).sum(1).mean())
            peak=float(np.linalg.norm(offset,axis=1).max())
            scale=min(1.,.35/max(peak,1e-9))
            if scale<1.:
                from dataclasses import replace
                after=refine(replace(receipt,action=tuple(scale*d for d in receipt.action)))
            refined=bool(guardian(original,after.copy()))
            accept=refined or bool(guardian(original,original))
            events.append(dict(source=tag,index=i,remaining=int(mask.sum()),accepted=accept,
                               receipt=receipt.digest,delta_mse=mse,peak_m=peak,residual_scale=scale,refined=refined,raw_rechecked=not refined,
                               dy_max=float(np.max(abs(after[:,1]-original[:,1])))))
            if self.adapted:events[-1].update(self.net.logit_head.last)
            if diagnose:
                from scoring import evaluate
                events[-1]['residual']=evaluate(receipt,refine)
            if accept:
                self.hidden=out['next_hidden'].clone()
                self.step+=1
                return (after if refined else original),events
            mask[0,idx]=False
        return None,events
