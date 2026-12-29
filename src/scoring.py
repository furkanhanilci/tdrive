"""Post-selection diagnostics only. No candidate sorting or motor authority."""
import numpy as np
import torch
from dataclasses import replace

def motion(path):
    xy=np.vstack(([0.,0.],path[:,:2]))
    vel=np.diff(xy,axis=0)*2
    acc=np.diff(vel,axis=0)*2
    jerk=np.diff(acc,axis=0)*2
    speed=np.linalg.norm(vel,axis=1)
    bend=np.diff(np.unwrap(np.arctan2(vel[:,1],vel[:,0])))
    moving=(speed[1:]>.5)&(speed[:-1]>.5)
    curvature=np.abs(bend[moving])*4/(speed[1:]+speed[:-1])[moving]
    return dict(x4=float(path[-1,0]),ay_proxy=float(abs(acc[:,1]).max()),
                curvature=float(curvature.max(initial=0)),jerk_proxy=float(np.linalg.norm(jerk,axis=1).max()))

def evaluate(receipt,refine):
    """M12 four (dv,dy) knots. Evaluate all eight points against the selected reference."""
    def score(action):
        p=refine(replace(receipt,action=tuple(map(float,action))))
        d=p[:,:2]-receipt.raw()[:,:2]
        return float(np.mean(np.sum(d*d,axis=1)))
    a=np.array(receipt.action)
    first=np.zeros_like(a)
    first[0]=a[0]
    value=score(a)
    corrected=refine(receipt)
    nominal=receipt.raw()
    def proximity(p):
        return np.mean(np.square(np.diff(np.vstack(([0.,0.],p[:,:2])),axis=0)*2),axis=0)
    return dict(progress_delta=float(corrected[-1,0]-nominal[-1,0]),
                mean_delta_v2=(proximity(corrected)-proximity(nominal)).tolist(),
                corrected=motion(corrected),action=a.tolist(),first_only_mse=score(first),all_mse=value,
                removed_delta=[value-score(np.where(np.arange(8)==j,0.,a)) for j in range(8)])

def audit(net,rows,x,mask,claims,fb,hidden,world,base,original):
    def logits(data,m,prior):
        joint,state,_=net.encode(data,m,claims,fb,prior)
        return net.logit_head(joint)[0,:,0].clone()
    z=logits(x,mask,hidden)
    shifted=logits(x,mask,torch.ones((1,1,net.config.hidden_dim)))
    shift=(shifted-z)
    sensitivity=[]
    for j in range(10):
        arg=x.clone()
        arg[:,:,j]=arg[:,:,j].mean()
        sensitivity.append((z-logits(arg,mask,hidden)).tolist())
    def pick(m,data):
        if not m.any():return None
        idx=int(net.act(data,m,claims,fb,hidden,deterministic=True)['j'].item())
        return list(rows[idx][:2])
    candidates=[]
    for j,(tag,i,path) in enumerate(rows):
        risk=world[tag,i] if world is not None else None
        candidates.append(dict(source=tag,index=i,features=x[0,j].tolist(),logit=z[j].item(),
            screen=bool(base[0,j]),valid=bool(mask[0,j]),risk_peak=float(max(risk)) if risk is not None else None,
            logit_minus_neutral=[v[j] for v in sensitivity],**motion(path)))
    return dict(without_world=pick(base,original),risk_only=pick(base,x),first=pick(mask,x),hidden_shift_range=float(shift.max()-shift.min()),
                candidates=candidates)
