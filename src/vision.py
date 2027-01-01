"""Capture-time one-to-one camera and radar association, CARLA LH x forward/y right."""
import numpy as np
import math,os,socket,json
from pathlib import Path
from collections import deque
F=192/math.tan(math.radians(35))
def to_world(p,x,y):
    c,s=math.cos(p[2]),math.sin(p[2])
    return p[0]+x*c-y*s,p[1]+x*s+y*c
def to_body(p,x,y):
    c,s=math.cos(p[2]),math.sin(p[2])
    x,y=x-p[0],y-p[1]
    return x*c+y*s,y*c-x*s

def project(b):
    l,t,r,h,k,score=b
    if k not in (1,2,3,4,6,8) or h<=111 or not 0<score<=1 or r<=l or h<=t:return
    if not all(math.isfinite(x) for x in b):return
    z=1.6*F/(h-108)
    w=(r-l)*z/F
    if not 1<z<65 or (k in (3,6,8) and not .62<w<5.5):return
    if k==1 and (w>1.7 or (h-t)<1.1*(r-l)):return
    return [z+.8,z*((l+r)/2-192)/F,'pedestrian' if k==1 else 'vehicle',score,w,k]

def suppress(points):
    keep=[]
    for p in sorted(points,key=lambda z:-z[3]):
        if any(abs(p[0]-q[0])<max(1.45,.16*q[0]) and abs(p[1]-q[1])<max(.55,.42*max(q[4],p[4])) for q in keep):continue
        keep.append(p)
    return keep

def road_tilt(x,y,height):
    """Slope of the road against the body, from the returns of the road itself. Braking dips the nose by .7 deg."""
    near=(x>8.)&(x<45.)&(abs(y)<7.)
    slope=height[near]/x[near]
    slope=slope[abs(slope)<.02]
    return float(np.median(slope)) if len(slope)>=30 else 0.

def radar_points(raw):
    if not raw:return np.empty((0,3))
    a=np.frombuffer(raw,dtype=np.float32).reshape(-1,4)
    v,h,e,r=a.T
    z=r*np.sin(e)
    x=2.4+r*np.cos(e)*np.cos(h)
    y=r*np.cos(e)*np.sin(h)
    valid=(np.abs(v)<35)&np.isfinite(a).all(axis=1)
    tilt=road_tilt(x[valid],y[valid],.8+z[valid])
    ok=valid&(z-tilt*x>-.52)&(abs(y)<7)&(x>2.45)
    return np.stack((x[ok],y[ok],v[ok]),axis=1).astype(float)

class Tracker:
    def __init__(self,association_frames=6):
        self.association_frames=association_frames
        self.tracks={}
        self.uid=0
        self.samples={}
        self.last=-1
    def step(self,f,pose,speed,boxes,radar,fuse=True,multiple=True,road=None):
        if f<self.last:raise ValueError('time travel')
        if f==self.last:return
        self.last=f
        points=suppress(p for b in boxes if (p:=project(b)))
        self.tracks={k:t for k,t in self.tracks.items() if 0<=f-t['frame']<=self.association_frames}
        self.samples={k:v for k,v in self.samples.items() if k in self.tracks}
        used=set()
        for x,y,kind,conf,width,label in points:
            if abs(y)>6 or conf<.23:continue
            radial=None
            if fuse and len(radar):
                select=radar[(abs(radar[:,0]-x)<max(2.1,.27*x))&(abs(radar[:,1]-y)<(.55 if kind=='pedestrian' else 1.35))]
                if len(select):
                    depth=float(np.median(select[:,0]))
                    hits=select[abs(select[:,0]-depth)<1.3]
                    if len(hits):
                        y=y*(depth-.8)/(x-.8)
                        x=depth
                        radial=float(np.median(hits[:,2]))
            wx,wy=to_world(pose,x,y)
            candidates=[]
            for idx,t in self.tracks.items():
                if idx==0 or idx in used:continue
                dt=(f-t['frame'])*.05
                dx,dy=wx-t['wx']-dt*t['vx'],wy-t['wy']-dt*t['vy']
                if abs(dx)<max(1.7,.18*x)+5*dt and abs(dy)<1.8+dt*2:
                    candidates.append((math.hypot(dx,dy),idx))
            _,key=min(candidates,default=(None,None))
            if key in used:continue
            if key is not None:
                t=self.tracks[key]
                if kind!=t['kind']:continue
                dt=(f-t['frame'])*.05
                vx=t['vx']+.18*((wx-t['wx'])/dt-t['vx'])
                vy=t['vy']+.18*((wy-t['wy'])/dt-t['vy'])
                wx=.75*wx+.25*(t['wx']+dt*t['vx'])
                wy=.75*wy+.25*(t['wy']+dt*t['vy'])
            else:
                if conf<.47 and not (radial is not None and conf>.32):continue
                self.uid+=1
                key=self.uid
                vx=vy=0.
            c,s=math.cos(pose[2]),math.sin(pose[2])
            along=c*vx+s*vy
            side=max(-4.,min(4.,c*vy-s*vx))
            if kind=='vehicle':
                history=self.samples.setdefault(key,deque(maxlen=8))
                history.append((f,wx,wy))
                # Median displacement in one body frame. Do not gate longitudinal proximity.
                slopes=[(c*(wy-oy)-s*(wx-ox))/((f-of)*.05) for of,ox,oy in history if 3<=f-of<=8]
                if len(slopes)>=3:
                    side=float(np.clip(np.median(slopes),-4.,4.))
            if radial is not None:
                norm=math.hypot(x-2.4,y)
                vel=speed+(radial*norm-side*y)/max(x-2.4,.5)
                if abs(vel)<29:
                    along=vel if abs(vel-along)>2 else .7*vel+.3*along
            if kind=='pedestrian':along=max(-3.,min(3.,along))
            self.tracks[key]=dict(id='rgb'+str(key),wx=wx,wy=wy,vx=along*c-side*s,vy=side*c+along*s,
                frame=f,kind=kind,radial=radial,conf=conf,width=width,label=label)
            used.add(key)
        # Radar-only range evidence has no semantic class. Require several coherent returns
        # away from the ground and in the driving corridor. Do not re-label a matched object.
        if fuse and len(radar):
            # The corridor is the lane measured by the camera. Straight ahead lies a guard rail beyond every bend.
            centre=0. if road is None else np.interp(radar[:,0],*np.asarray(road).T)
            inside=radar[(abs(radar[:,1]-centre)<1.12)&(radar[:,0]>3.)&(radar[:,0]<55)]
            if len(inside)>=3:
                center=inside[inside[:,0].argmin()]
                close=inside[(inside[:,0]-center[0]<2.)&(abs(inside[:,2]-center[2])<1.5)]
                if len(close)>=3:
                    x,y,rv=np.median(close,axis=0).tolist()
                    wx,wy=to_world(pose,x,y)
                    found=any(abs(x-to_body(pose,p['wx'],p['wy'])[0])<max(3.,.25*x) and
                              abs(y-to_body(pose,p['wx'],p['wy'])[1])<1.85 for k,p in self.tracks.items() if k!=0)
                    if found:self.tracks.pop(0,None)
                    else:
                        along=speed+rv
                        self.tracks[0]=dict(id='doppler',wx=wx,wy=wy,vx=along*math.cos(pose[2]),vy=along*math.sin(pose[2]),
                            frame=f,kind='unknown',radial=rv,conf=min(1.,len(close)/8.),width=1.8,label=0)
        if not multiple and self.tracks:
            idx=min(self.tracks,key=lambda k:math.hypot(self.tracks[k]['wx']-pose[0],self.tracks[k]['wy']-pose[1]))
            self.tracks={idx:self.tracks[idx]}
    def predict(self,f,pose):
        out=[]
        c,s=math.cos(pose[2]),math.sin(pose[2])
        for t in self.tracks.values():
            dt=(f-t['frame'])*.05
            if not 0<=dt<=.3:continue
            x,y=to_body(pose,t['wx']+dt*t['vx'],t['wy']+dt*t['vy'])
            out.append(dict(id=t['id'],x=x,y=y,vx=t['vx']*c+t['vy']*s,vy=t['vy']*c-t['vx']*s,
                            age_ms=round(dt*1000),kind=t['kind'],radial=t['radial'],conf=t['conf'],width=t['width'],label=t['label']))
        return out

class Camera:
    def __init__(self):
        self.s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
        self.s.settimeout(None)
        self.s.connect(".local/ssd.sock")
        self.f=self.s.makefile('rb')
    def infer(self,images):
        import cv2
        front=cv2.resize(images[0],(384,216),interpolation=cv2.INTER_AREA)
        zoom=cv2.resize(images[0][170:370,300:660],(384,216))
        wide=cv2.resize(images[0][120:420,210:750],(384,216))
        self.s.sendall(bytes([3])+front.tobytes()+zoom.tobytes()+wide.tobytes())
        msg=json.loads(self.f.readline(1000000))
        boxes=msg['boxes'][0]
        self.profile=[msg["gpu_ms"],msg["peak"],msg["reserved"]]
        self.single=list(boxes)
        for crop,(x,y,w,h) in zip(msg['boxes'][1:],[(120,68,144,80),(84,48,216,120)]):
            for l,t,r,b,k,conf in crop:
                if b<210 and l>1 and r<383:boxes.append([x+l*w/384,y+t*h/216,x+r*w/384,y+b*h/216,k,conf])
        return boxes,msg['gpu_ms']
    def close(self):
        self.f.close()
        self.s.close()


class Detr(Camera):
    def __init__(self):
        self.s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
        self.s.connect('.local/detr.sock')
        self.f=self.s.makefile('rb')
    def infer(self,images):
        if images[0].shape!=(540,960,4):raise ValueError('front resolution')
        self.s.sendall(memoryview(images[0]).cast('B'))
        r=json.loads(self.f.readline())
        self.profile=r['profile']
        self.single=r['boxes']
        return self.single,self.profile[0]
