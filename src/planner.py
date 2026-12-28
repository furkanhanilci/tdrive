"""Simulation-only risk arbitration. Model choices cannot remove the deterministic stop."""
import math,numpy as np
from semantic import LABELS
from dynamics import sat

def verify(scores,actors,occ,signal):
    blind=occ['shadow']>0
    ped=any(o['kind']=='pedestrian' and 0<o['x']<50 and abs(o['y'])<5 for o in actors)
    cut=any(o['kind']=='vehicle' and 0<o['x']<45 and abs(o['y'])>1 and o['y']*o['vy']<-.8 for o in actors)
    queued=any(0<o['x']<50 and abs(o['y'])<2.3 and o['kind']!='pedestrian' for o in actors)
    facts=[not(blind or ped or cut or queued or signal),blind,queued,ped,cut,signal]
    if scores is None:return 'NO_SAMPLE','UNKNOWN',float(blind or ped or cut)
    a=np.asarray(scores,float)
    if a.shape!=(2,6) or not np.isfinite(a).all() or (a<0).any() or not np.allclose(a.sum(1),1):raise ValueError('semantic schema')
    a=a**(1/.75)
    a/=a.sum(axis=1,keepdims=True)
    k=int(a[0].argmax())
    if a[1].argmax() in (3,4,5) and a[1].max()>.55:k=int(a[1].argmax())
    disagrees=int(a[0].argmax()!=a[1].argmax())
    if not k and not facts[0]:return 'CONFLICT',LABELS[k],1.
    if not facts[k]:return 'HIGH_UNCERTAINTY',LABELS[k],.8
    return 'VERIFIED',LABELS[k],float(min(1,.5*disagrees+1-max(a[:,k])))

def pool(pred,v,corridor):
    if pred is None:return []
    a=np.asarray(pred,float)
    if a.shape!=(6,8,3) or not np.isfinite(a).all():raise ValueError('trajectory schema')
    valid=[]
    for xy in a:
        x,y=xy[:,:2].T
        if np.min(np.diff(np.r_[0,x]))<-.15 or x[-1]<0:continue
        lateral=y-np.interp(x,*corridor.T)
        if max(abs(lateral[:4]))>.88:continue
        # Fit first 1.5 s along-track acceleration. A network trajectory is a proposal only.
        t=np.array([.5,1,1.5])
        acc=float(2*np.dot(t*t,x[:3]-v*t)/np.dot(t*t,t*t))
        if -6.5<=acc<=3.5:valid.append((acc,float(lateral[1])))
    return valid

def choose(v,want,goal,prev,occ,state,proposals,off):
    mode,claim,u=state
    verified=mode=='VERIFIED' and claim in ('CROSSING','CUT_IN','OCCLUDED','WAITING','SIGNAL')
    blind=occ['blind']
    weight=0. if 'risk' in off else min(1.,.65*u+.35*verified)
    # Nominal and braking continuations share a 0.4 s prefix. Only the first action is executed.
    choices=[(want,0.,'nominal')]+[(a,y,'dit') for a,y in proposals]
    if blind<65 and 'branch' not in off:
        choices.extend((min(want,a),0.,'contingency') for a in (0.,-1.,-2.,-3.5,-5.))
    rank=[]
    for a,y,source in choices:
        vp=max(0,v+.4*a)
        prefix=.2*(v+vp)
        distance=prefix+vp*vp/(2*4.)
        residual=np.maximum(0.,distance+np.array([0.,1.,2.,4.])-blind)
        # Equal-weight empirical upper tail, alpha=0.75.
        risk=(1-weight)*np.mean(residual**2)+weight*np.max(residual**2)
        cost=(v+a-goal)**2+.4*(a-want)**2+(.35+weight)*(a-prev)**2+.5*y*y+3*risk
        rank.append((cost,a,y,source))
    _,win,bias,source=min(rank)
    return win,bias,source,weight
