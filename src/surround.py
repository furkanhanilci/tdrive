"""Metric axial depth -> CARLA body coordinates. No map/truth input."""
import numpy as np
from math import tan,radians,cos,sin

MOUNTS={'front':(.8,0,0),'front_left':(.27,-.55,-55),'front_right':(.27,.55,55),
        'rear':(-2,0,180),'rear_left':(-.32,-.55,-110),'rear_right':(-.32,.55,110)}

def backproject(cam,u,v,depth,h,w):
    x,y,yaw=MOUNTS[cam]
    yaw=radians(yaw)
    c,s=cos(yaw),sin(yaw)
    focal=w/2/tan(radians(35))
    side=(u-w/2)*depth/focal
    return x+c*depth-s*side,y+s*depth+c*side,1.6-(v-h/2)*depth/focal

def align(depth,raw):
    # Alternate returns to distinguish scale estimation and an internal residual check.
    # Correlated radar returns do not constitute an independent truth set.
    from mapfree import points3
    p=points3(raw)
    h,w=depth.shape
    x=p[:,0]-.8
    f=w/2/tan(radians(35))
    u=np.rint(w/2+f*p[:,1]/x).astype(int)
    v=np.rint(h/2+f*(1.6-p[:,2])/x).astype(int)
    keep=(u>=0)&(u<w)&(v>=0)&(v<h)
    d=depth[v[keep],u[keep]]
    x=x[keep]
    ok=np.isfinite(d)&(d>0)
    d,x=d[ok],x[ok]
    if len(d)<6:return dict(n=len(d),scale=None)
    scale=float(np.median(x[::2]/d[::2]))
    def mae(k):return float(np.mean(abs(k*d[1::2]-x[1::2])))
    return dict(n=len(d),scale=scale,holdout_n=len(d)//2,raw_mae=mae(1.),aligned_mae=mae(scale))

def fuse(depths,masks,scale=1.,step=4):
    if set(depths)!=set(MOUNTS) or set(masks)!=set(MOUNTS):raise ValueError('rig')
    support=np.zeros((400,400),np.uint8)
    instances=np.zeros_like(support)
    counts={}
    for i,name in enumerate(MOUNTS):
        im=depths[name]
        h,w=im.shape
        v,u=np.mgrid[0:h:step,0:w:step]
        # Front Doppler only calibrates the front frustum.
        d=im[v,u]*(scale if name=='front' else 1.)
        if not np.isfinite(d).all() or not (d>0).any():raise ValueError('depth')
        x,y,z=backproject(name,u+.5,v+.5,d,h,w)
        a,b=np.floor(200+x*4).astype(int),np.floor(200+y*4).astype(int)
        ok=(d>1)&(a>=0)&(b>=0)&(a<400)&(b<400)&(z>.24)&(z<3.2)
        mask=masks[name]
        mh,mw=mask.shape
        semantic=ok&mask[v*mh//h,u*mw//w]
        support[a[ok],b[ok]]|=1<<i
        instances[a[semantic],b[semantic]]|=1<<i
        counts[name]=int(np.count_nonzero(support&(1<<i)))
    overlap=(support&(support-1))!=0
    info=dict(views=counts,occupied_cells=int((support>0).sum()),overlap_cells=int(overlap.sum()),
              grounded_cells=int((instances>0).sum()))
    return support,instances,info
