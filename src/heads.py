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

class LampTracker:
    def __init__(self):
        self.votes=deque(maxlen=3)
        self.distance=None
        self.last=None
    def step(self,im,path,v,dt=.05):
        options=aspects(im,path)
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
