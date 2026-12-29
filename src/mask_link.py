"""Image-space association in the calibrated forward camera. A mask can own only one track."""
import numpy as np

def associate(tracks,masks):
    ih,iw=masks.shape[-2:]
    occupied=set()
    pairs=[]
    for t in tracks:
        if t['x']<=.8 or t['kind']=='unknown':continue
        f=iw/2/np.tan(np.deg2rad(35))
        u=iw/2+f*t['y']/(t['x']-.8)
        foot=ih/2+f*1.6/(t['x']-.8)
        for i,m in enumerate(masks):
            y,x=np.nonzero(m)
            if not len(x):continue
            w=max(1.,float(np.ptp(x)))
            h=max(1.,float(np.ptp(y)))
            error=abs(u-np.median(x))/w+abs(foot-max(y))/h
            if error<.9:pairs.append((error,i,t['id']))
    matched={}
    for cost,i,key in sorted(pairs):
        if i in occupied or key in matched:continue
        matched[key]=i
        occupied.add(i)
    return matched

def evidence(histories):
    previous={}
    transitions=[]
    for frame,tracks,masks in histories:
        current=associate(tracks,masks)
        transitions.append(dict(frame=frame,instances=current,continued=sorted(set(previous)&set(current))))
        previous=current
    return transitions

def corridor_support(support,grounded,paths):
    """Fraction of 25 cm cells within ego footprint with semantic or multi-view support."""
    if support.shape!=(400,400) or grounded.shape!=support.shape:raise ValueError('BEV grid')
    mask=((support&(support-1))!=0)|(grounded!=0)
    out=[]
    for p in paths:
        density=[]
        for x,y,h in p:
            c,s=np.cos(h),np.sin(h)
            u,v=np.mgrid[-2:2.01:.25,-1:1.01:.25]
            a=np.floor(200+4*(x+c*u-s*v)).astype(int)
            b=np.floor(200+4*(y+s*u+c*v)).astype(int)
            ok=(a>=0)&(a<400)&(b>=0)&(b<400)
            density.append(float(mask[a[ok],b[ok]].sum()/a.size))
        out.append(density)
    return out
