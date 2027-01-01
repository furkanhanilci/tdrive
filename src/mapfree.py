"""Online sensor geometry. X forward, Y right, Z up, distances in m."""
from collections import deque
import math
import cv2
import numpy as np
from vision import to_body,to_world

F=480/math.tan(math.radians(35))
X=np.linspace(4.5,22.,40)
WIDTH=8.          # m to each side. In a sharp turn the lane leaves a 4 m strip within 10 m.
GRID=.035
Y=np.arange(-WIDTH,WIDTH+.01,GRID)
PAD=64
ROWS=np.arange(len(X))[:,None]
MX=(480+F*Y[None,:]/(X[:,None]-.8)).astype('f')
MY=(270+F*1.6/(X[:,None]-.8)+np.zeros_like(MX)).astype('f')
def ridge(im):
    roi=cv2.remap(im,MX,MY,cv2.INTER_LINEAR)
    v=cv2.cvtColor(roi,cv2.COLOR_BGRA2GRAY).astype('f')
    left,right=np.roll(v,5,axis=1),np.roll(v,-5,axis=1)
    v-=np.maximum(left,right)
    # Zero columns at both ends, so that a search band may reach past the strip.
    return np.pad(np.where(abs(Y)<WIDTH-.2,v,0.),((0,0),(PAD,PAD)))


def band(raw,centre,half):
    """Contrast within `half` of a line and the offset from it, without scanning the whole strip."""
    step=np.arange(-int(half/GRID)-2,int(half/GRID)+3)
    near=np.clip(np.rint((centre+WIDTH)/GRID).astype(int),-PAD-step[0],len(Y)+PAD-1-step[-1])[:,None]+step
    err=abs(near*GRID-WIDTH-centre[:,None])
    return np.where((err<half)&(raw[ROWS,near+PAD]>10),np.minimum(raw[ROWS,near+PAD],50),0.),err,near
def extend(road,far=80.):
    """Continue at the last heading. Interpolation past the end would hold y, a lane running straight ahead."""
    x=np.arange(road[-1,0]+1.,far+1.)
    slope=(road[-1,1]-road[-2,1])/(road[-1,0]-road[-2,0])
    return np.vstack((road,np.c_[x,road[-1,1]+slope*(x-road[-1,0])]))


POWERS=np.c_[np.ones_like(X),X,X*X]
QUADRATIC=np.linalg.pinv(POWERS)
SUPPORT=20        # of 80 border points. Kerbs and shadows on an unmarked road reached 16.

def fit(raw,prior):
    """Two painted borders near a prior centre line. Returns the centre polynomial or None, and its support."""
    rows,found=[],[]
    for side in [-1,1]:
        w,err,near=band(raw,prior+side*1.78,1.05)
        w=w/(1+err*err*4)
        j=w.argmax(1)
        good=np.flatnonzero(w.max(1)>0)
        rows.append(good)
        found.append(Y[near[good,j[good]]]-side*1.78)
    rows,z=np.concatenate(rows),np.concatenate(found)
    if len(z)<SUPPORT:return None,len(z)
    mat=POWERS[rows]
    prior_c=QUADRATIC@prior
    reg=np.diag([1.,250.,90000.])
    c=prior_c.copy()
    for _ in range(3):
        w=1/np.maximum(1.,abs(mat@c-z)/.14)
        c=np.linalg.solve(mat.T@(mat*w[:,None])+reg,mat.T@(w*z)+reg@prior_c)
    c[2]=np.clip(c[2],-.018,.018)
    return (None if abs(c[0])>1.45 else c),len(z)


def paint(raw,c):
    """Painted contrast lying on both borders of a fitted lane."""
    if c is None:return -1.
    centre=POWERS@c
    return sum(band(raw,centre+side*1.78,.2)[0].max(1).sum() for side in (-1,1))


LEAD=.4           # m, how far the own lane misses the way to the sparse goal. 99 % of 7481 training frames stay within .43
FLOOR=.3          # a lane painted on both sides still wins when the goal is coarse, as in a lane change
NEARBY=np.array([5.,10.,15.])

def leads(c,x,y):
    """Share of the paint that counts for a lane. The edge of a parking bay can be painted better than the own
    lane. Then the lane that goes where the sparse goal lies is the own one, by a line or by an arc."""
    if c is None:return 1.
    lane=np.polynomial.polynomial.polyval(NEARBY,c)
    u=np.minimum(1.,NEARBY/max(5.,x))
    off=min(abs(lane-y*u).max(),abs(lane-y*u*u).max())
    return max(FLOOR,float(np.exp(-.5*(off/LEAD)**2)))


LIMIT=1.          # m, first two seconds of a plan around the corridor centre
RETURN_SPEED=10/3.6
SELECTION_KNOTS=6 # 3 s. A plan is followed until it is about 2 s old, and the follower then looks 1 s further.

def admissible(path,road,v,knots=4):
    """Corridor limit of a plan. It decides what may be followed, never which plan is taken.

    A path starts at the car, so a car already outside the limit could not follow any plan, not even
    one leading back. Only then, and only slowly, a plan passes if every point ahead keeps or reduces
    the offset until it is inside the limit, and it stays inside from there on.
    """
    gap=abs(path[:,1]-np.interp(path[:,0],*road.T))
    if gap[:knots].max()<LIMIT:return True
    start=abs(np.interp(0.,*road.T))
    if start<LIMIT or v>RETURN_SPEED:return False
    gap=np.r_[start,gap[path[:,0]>0.]]
    inside=np.flatnonzero(gap<LIMIT)
    return bool(len(inside) and (np.diff(gap[:inside[0]+1])<=1e-6).all() and (gap[inside[0]:]<LIMIT).all())


class Corridor:
    def __init__(self):self.last=None
    def read(self,im,pose,aim,enabled=True):
        # A single sparse next goal, never the polylines of the scorer.
        x,y=aim
        if x<=0:raise ValueError('sparse goal behind vehicle')
        nav=np.arctan2(y,x)
        raw=ridge(im)
        # The goal is sparse, so also start to both sides of it. The picture decides.
        goal=X*np.tan(nav)*np.minimum(1.,X/max(5.,x))
        worth=lambda c:paint(raw,c)*leads(c,x,y)
        c,support=max((fit(raw,goal+o) for o in (0.,-.8,.8)),key=lambda k:worth(k[0]))
        if self.last is not None:
            # Read from the memory as well and keep what the picture supports better. Memory alone
            # feeds its own error back in a bend until the corridor sits on the neighbouring line.
            prev=np.array([to_body(pose,*p) for p in self.last])
            held,count=fit(raw,np.interp(X,prev[:,0],prev[:,1]))
            if worth(c)<=max(worth(held),0.):c,support=held,count
        ok=enabled and c is not None
        d=np.arange(-2.,34.,1.)
        if ok:b=np.polynomial.polynomial.polyval(d,c)
        elif self.last is None or not enabled:b=d*math.tan(nav)
        else:
            b=np.interp(d,prev[:,0],prev[:,1])
            b+=np.clip((y-np.interp(x,d,b))/max(x,10),-.08,.08)*d*.18
        self.last=[to_world(pose,x,y) for x,y in zip(d,b)]
        return extend(np.c_[d,b]),support,ok


FAR=np.arange(23.,51.)
SIDE=np.arange(-20.,20.01,.05)
FX=(480+F*SIDE[None]/(FAR[:,None]-.8)).astype('f')
FY=(270+F*1.6/(FAR[:,None]-.8)+np.zeros_like(FX)).astype('f')
# Weights of the last twelve metres in their parabola one metre further.
AHEAD=np.array([144.,12.,1.])@np.linalg.pinv(np.vander(np.arange(12.),3))
def follow_borders(im,road):
    return read_borders(im,road)[0]
def read_borders(im,road):
    """Lane centre beyond the fitted 22 m, following the painted borders metre by metre.

    `road` is only a continuation out there. Each metre starts from the bend of the last twelve and moves
    halfway to the paint found beside it. Without paint the bend goes on. Ending it after a gap was worse on
    359 independent scenes of Town03/05, .607 against .572 m, though better at junctions, .713 against .771 m.
    Also returns which of the metres 23 to 50 had paint.
    """
    view=cv2.cvtColor(cv2.remap(im,FX,FY,cv2.INTER_LINEAR),cv2.COLOR_BGRA2GRAY).astype('f')
    contrast=view-np.maximum(np.roll(view,5,axis=1),np.roll(view,-5,axis=1))
    near=road[road[:,0]<=22.]
    y=near[-12:,1].tolist()
    painted=[]
    for row in contrast:
        guess=float(AHEAD@y[-12:])
        seen=[]
        for side in (-1.78,1.78):
            a,b=np.searchsorted(SIDE,(guess+side-.6,guess+side+.6))
            if b>a and row[a:b].max()>8:seen.append(SIDE[a+row[a:b].argmax()]-side)
        agree=seen and max(seen)-min(seen)<.7
        painted.append(bool(agree))
        y.append(.5*guess+.5*float(np.mean(seen)) if agree else guess)
    return extend(np.vstack((near,np.c_[FAR,y[12:]]))),np.array(painted)


def points3(raw):
    if not raw:return np.empty((0,4))
    rv,h,e,r=np.frombuffer(raw,dtype='f').reshape(-1,4).T
    pts=np.c_[2.4+r*np.cos(h)*np.cos(e),r*np.sin(h)*np.cos(e),.8+r*np.sin(e),rv]
    return pts[np.isfinite(pts).all(1)&(pts[:,2]>.24)&(pts[:,2]<3.2)&(pts[:,0]>2.5)]
def occupancy(raw,tracks):
    # Columns cover .25 m laterally. Isolated single radar hits cannot prove free space.
    p=points3(raw)
    grid=np.zeros((130,80),np.uint8)
    ix=np.floor(p[:,0]*2).astype(int)
    iy=np.floor(p[:,1]*4+40).astype(int)
    valid=(ix>=0)&(ix<130)&(iy>=0)&(iy<80)
    np.maximum.at(grid,(ix[valid],iy[valid]),np.floor(10*p[valid,2]).astype('uint8'))
    blind=1000.
    for o in tracks:
        x,y=o['x'],o['y']
        if o['kind']=='pedestrian' or not 2<x<58 or abs(y)>5:continue
        if abs(o['vx'])>2.5:continue
        half=max(.7,min(1.25,.5*o['width']))
        hits=p[(abs(p[:,0]-x)<max(2.,.13*x))&(abs(p[:,1]-y)<half+.45)]
        if len(hits)<2:continue
        # Project angular extent at the near face onto the far sidewalk.
        depth=np.arange(x+.5,min(65.,x+10.),.5)
        lo=(y-half)*(depth-.8)/(x-.8)
        hi=(y+half)*(depth-.8)/(x-.8)
        if np.any((lo<4.)&(hi>-4.)) and abs(y)>1.35:
            blind=min(blind,x)
            for i,a,b in zip((depth*2).astype(int),lo,hi):
                row=grid[i,max(0,int(40+a*4)):max(0,int(40+b*4)+1)]
                row[row==0]=255
    return dict(occupied=int(((grid>0)&(grid<255)).sum()),shadow=int((grid==255).sum()),blind=blind)

class Lamps:
    def __init__(self):
        self.votes=deque(maxlen=3)
        self.red=False
        self.distance=None
    def step(self,im,path,v):
        roi=im[30:268,180:780,:3]
        hsv=cv2.cvtColor(roi,cv2.COLOR_BGR2HSV)
        h,s,b=cv2.split(hsv)
        options=[]
        for name,test in [('red',(h<10)|(h>170)),('green',(h>40)&(h<96))]:
            mask=(test&(s>115)&(b>160)).astype('uint8')
            n,_,regions,_=cv2.connectedComponentsWithStats(mask)
            for x,y,w,a,size in regions[1:]:
                if not (2<=size<=440 and .45<w/a<2.2):continue
                px=x+w/2+180
                py=y+a/2+30
                z=F*3./max(1.,270-py)
                if not 4<z<80:continue
                lateral=(px-480)*z/F
                error=abs(lateral-np.interp(z,*path.T))
                if error>5:continue
                r=max(4,w*2)
                surround=b[max(0,y-r):y+a+r,max(0,x-r):x+w+r]
                if (surround<95).mean()<.25:continue
                options.append((error,z,name))
        chosen=min(options,default=(None,None,'unknown'))
        self.votes.append(chosen[2])
        if self.distance is not None:self.distance=max(0.,self.distance-v*.05)
        if self.votes.count('red')>=2 and chosen[2]=='red':
            self.red=True
            self.distance=chosen[1] if self.distance is None else .9*self.distance+.1*chosen[1]
        if self.votes.count('green')>=2:
            self.red=False
            self.distance=None
        return (self.distance if self.red else None),chosen[2]
