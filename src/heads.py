"""RGB-only three-aspect traffic head hypothesis. No map or simulator dependencies."""
import cv2
import numpy as np
from collections import deque
from mapfree import F

def aspects(im,path):
    # Search along the measured corridor. Its continuation lowers recall on real lamps and adds false ones.
    path=path[path[:,0]<=33.]
    h,s,b=cv2.split(cv2.cvtColor(im[60:254,240:720,:3],cv2.COLOR_BGR2HSV))
    # Relative contrast against the two unlit sections of a vertical housing.
    candidates=[]
    for label,color,axis in [('red',(h<=8)|(h>=172),1),('green',(h>=46)&(h<=77),-1),('yellow',(h>=19)&(h<=35),0)]:
        count,_,stats,_=cv2.connectedComponentsWithStats((color&(s>=41)&(b>=191)).astype('uint8'))
        for x,y,w,a,size in stats[1:]:
            if not 1<=size<=80 or max(w,a)>10:continue
            cx,cy=x+w//2,y+a//2
            span=210-cy
            scale=(1. if axis==1 else (.88 if axis==-1 else .94))
            z=4.9*F*scale/span
            if not 14<z<100:continue
            err=abs((cx-240)*z/F-np.interp(z,*path.T))
            if err>1.95:continue
            peak=float(b[y:y+a,x:x+w].max())
            saturation=float(s[y:y+a,x:x+w].max())
            if peak<206 or saturation < (50 if z>=68 else 72):continue
            cols=slice(max(0,cx-1),cx+2)
            offsets=np.arange(max(2,round(.055*span)),max(4,round(.139*span)))
            if not axis:offsets=np.r_[-offsets[:len(offsets)//2+1],offsets[:len(offsets)//2+1]]
            else:offsets=offsets*axis
            if min(cy+offsets)<0 or max(cy+offsets)>=len(b):continue
            surround=b[cy+offsets,cols].astype(float)
            contrast=peak-np.median(surround)
            if contrast<27 or np.median(s[cy+offsets,cols])>60:continue
            candidates.append((err-.006*contrast+.014*z-.005*saturation,z,label,cx+240,cy+60))
    return sorted(candidates)

def observe(im,path,boxes):
    """State and range of the ego lamp from learned traffic-light boxes [x1,y1,x2,y2,score] of the same picture."""
    path=path[path[:,0]<=33.]
    kept=[]
    for b in sorted(boxes,key=lambda b:-b[4]):
        w,h=b[2]-b[0],b[3]-b[1]
        # Heads that face another road appear wide.
        if b[4]<.3 or h<1.1*w:continue
        if any(max(0,min(b[2],c[2])-max(b[0],c[0]))*max(0,min(b[3],c[3])-max(b[1],c[1]))>.3*min(w*h,(c[2]-c[0])*(c[3]-c[1])) for c in kept):continue
        kept.append(b)
    found=[]
    for l,t,r,b,_ in kept:
        span=270-(t+b)/2
        crop=im[max(0,int(t)):int(b)+2,max(0,int(l)):int(r)+2,:3]
        if span<6 or min(crop.shape[:2])<2:continue
        z=min(100.,4.9*F/span+.8)
        err=abs(((l+r)/2-480)*z/F-np.interp(z,*path.T))
        h,s,v=cv2.split(cv2.cvtColor(crop,cv2.COLOR_BGR2HSV))
        lit=(s>=80)&(v>=170)
        count=dict(red=int((lit&((h<=8)|(h>=172))).sum()),green=int((lit&(h>=46)&(h<=90)).sum()),
                   yellow=int((lit&(h>=16)&(h<=35)).sum()))
        label=max(count,key=count.get)
        if err<8. and count[label]:found.append((float(err),label,float(z)))
    _,label,z=min(found,default=(0.,'unknown',None))
    return dict(seen=any(b[4]>=.2 for b in boxes),label=label,z=z)

class LampTracker:
    def __init__(self):
        self.votes=deque(maxlen=3)
        self.distance=None
        self.last=None
        self.support=None
    def confirm(self,seen,travelled,v):
        """Learned evidence of one keyframe, `travelled` metres ago. A missing box never releases a held lamp."""
        self.support=seen['seen']
        label=seen['label']
        if label=='green':
            self.distance=None
        elif label!='unknown':
            d=max(0.,seen['z']-24.-travelled)
            if label=='red' or d>v*.3+v*v/7:
                self.distance=d if self.distance is None else .7*self.distance+.3*d
    def step(self,im,path,v,dt=.05):
        options=aspects(im,path)
        # Colour alone took a hillside for a yellow lamp. A new stop needs a learned box somewhere in view.
        if self.support is False and self.distance is None:
            options=[o for o in options if o[2]=='green']
        if self.distance is not None:
            self.distance=max(0.,self.distance-dt*v)
            options=[o for o in options if abs(o[1]-24.-self.distance)<max(11.,.35*self.distance)]
        if not options:
            self.votes.append('unknown')
            return self.distance,'unknown'
        _,z,label,x,y=options[0]
        if self.last is not None and abs(x-self.last)>20:self.votes.clear()
        self.last=x
        self.votes.append(label)
        # Approximate an overhead far-side mounting. This offset must be validated on held-out approaches.
        if self.votes.count(label)>=2:
            d=max(0.,z-24.)
            if label=='green':self.distance=None
            elif label=='red' or (label=='yellow' and d>v*.3+v*v/7):
                self.distance=d if self.distance is None else .9*self.distance+.1*d
        return self.distance,label
