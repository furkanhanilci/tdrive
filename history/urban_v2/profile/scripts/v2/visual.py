"""CARLA RGB risk input. Optical projection uses no simulator actor information."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import math,time,json,socket,os,hashlib
from pathlib import Path
import numpy as np

FOCAL=192/math.tan(math.radians(35))
RIG=((.8,0,0),(.27,-.55,-55),(.27,.55,55),(-2,0,180),(-.32,-.55,-110),(-.32,.55,110))

def project(box,view):
    l,t,r,b,k,score=box
    if not all(map(math.isfinite,box)) or not(0<=l<r<=384 and 0<=t<b<=216 and b>111):
        return None
    if k not in (1,2,3,4,6,8) or not .2<=score<=1:return None
    x,y,heading=RIG[view]
    theta=math.radians(heading)
    z=1.6*FOCAL/(b-108)
    width=(r-l)*z/FOCAL
    if k in (3,6,8) and not .65<=width<=4.8:return None
    offset=z*((l+r)/2-192)/FOCAL
    if z>45:return None
    return (x+z*math.cos(theta)-offset*math.sin(theta),y+z*math.sin(theta)+offset*math.cos(theta),int(k),score)

class Track:
    def __init__(self):
        self.state=None
        self.seen=-1
        self.hits=0

    def update(self,frame,boxes,views):
        points=[p for group,idx in zip(boxes,views) for box in group if (p:=project(box,idx))]
        dt=(frame-self.seen)*.05
        if dt<=0:raise ValueError('nonmonotonic image')
        if dt>.4:self.state=None
        prev=self.state
        eligible=[]
        for x,y,k,score in points:
            if not 0<x<35 or abs(y)>(4.0 if k in (1,2,4) else 3.4):continue
            near=prev and (k==prev[2] or (k in (3,6,8) and prev[2] in (3,6,8))) and abs(x-prev[0])<4 and abs(y-prev[1])<1.5
            if score>=.48 or near:eligible.append((x,y,k,score,bool(near)))
        if eligible:
            x,y,k,score,near=min(eligible)
            self.hits=self.hits+1 if near else 1
            self.state=(.65*x+.35*prev[0] if near else x,y,k,score)
            self.seen=frame
        return points

class RGB:
    def __init__(self,world,car,actors,out,mode):
        import carla
        self.out=out
        out.mkdir(exist_ok=True)
        self.mode=mode
        self.q=[]
        self.sock=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
        self.sock.settimeout(2.)
        self.sock.connect(os.getenv("RGB_SOCKET","outputs/v2/vision/fast.sock"))
        self.stream=self.sock.makefile('rb')
        self.pool=ThreadPoolExecutor(max_workers=1)
        self.track=Track()
        self.future=None
        self.sent=-1
        self.result=-1
        self.last_rear=-1
        self.event=-1000
        self.last_risk=False
        self.meta={}
        self.clock={}
        self.poses={}
        self.multi=None
        self.radar=deque(maxlen=12)
        if mode=="tracks":
                bp=world.get_blueprint_library().find('sensor.other.radar')
                for k,v in dict(horizontal_fov=60,vertical_fov=10,range=45,points_per_second=6000,sensor_tick=.05).items():
                    bp.set_attribute(k,str(v))
                radar=world.spawn_actor(bp,carla.Transform(carla.Location(x=2.4,z=.8)),attach_to=car)
                actors.append(radar)
                radar.listen(self.radar.append)
        self.six=True
        for x,y,yaw in RIG[:6 if self.six else 1]:
            bp=world.get_blueprint_library().find('sensor.camera.rgb')
            for k,v in dict(image_size_x=384,image_size_y=216,fov=70,sensor_tick=.05 if x==.8 else .1 if x>0 else .2).items():
                bp.set_attribute(k,str(v))
            tf=carla.Transform(carla.Location(x=x,y=y,z=1.6),carla.Rotation(yaw=yaw))
            cam=world.spawn_actor(bp,tf,attach_to=car)
            actors.append(cam)
            q=deque(maxlen=5)
            cam.listen(q.append)
            self.q.append(q)

    def infer(self,imgs,ids,ts,rear):
        frame=imgs[0].frame
        import cv2
        front=np.frombuffer(imgs[0].raw_data,np.uint8).reshape(216,384,4)
        crop=cv2.resize(front[68:148,120:264],(384,216))
        if len(ids)==1:
            ids=[0,0,0]
            data=crop.tobytes()+front.tobytes()+cv2.resize(front[48:168,84:300],(384,216)).tobytes()
        else:
            data=crop.tobytes()+b''.join(im.raw_data for im in imgs[1:])
        self.sock.sendall(bytes([len(ids)])+data)
        result=json.loads(self.stream.readline(1000000))
        # A box truncated at the bottom of a crop has no visible ground contact.
        for j in ([0,2] if ids[-1]==0 else [0]):
            result['boxes'][j]=[b for b in result['boxes'][j] if b[3]<210]
        for b in result['boxes'][0]:
            b[:4]=[120+b[0]*144/384,68+b[1]*80/216,120+b[2]*144/384,68+b[3]*80/216]
        if ids[-1]==0:
            for b in result['boxes'][2]:
                b[:4]=[84+b[0]*216/384,48+b[1]*120/216,84+b[2]*216/384,48+b[3]*120/216]
        points=self.track_pending.update(frame,result['boxes'],ids)
        surround=None
        if rear:
            self.sock.sendall(bytes([3])+b''.join(im.raw_data for im in rear))
            extra=json.loads(self.stream.readline(1000000))
            back=[p for idx,group in enumerate(extra['boxes'],3) for b in group if (p:=project(b,idx))]
            surround=dict(frame=rear[0].frame,points=back,gpu_ms=extra['gpu_ms'])
        risk=bool(self.track_pending.state)
        if frame-self.event>=60 or (risk!=self.last_risk and frame-self.event>=10):
            rgb=np.frombuffer(imgs[0].raw_data,np.uint8).reshape(216,384,4)[:,:,2::-1]
            tmp=self.out/'event.tmp'
            with tmp.open('wb') as f:np.savez(f,rgb=rgb,ts=ts,frame=frame,risk=risk)
            tmp.replace(self.out/f'{frame}.npz')
            self.event=frame
            self.last_risk=risk
        sensor=dict(image_hash=hashlib.sha256(imgs[0].raw_data).hexdigest(),
                    preview=cv2.resize(front[:,:,:3],(4,3),interpolation=cv2.INTER_AREA)[:,:,::-1].tolist())
        return frame,self.track_pending,dict(sensor=sensor,points=points,surround=surround,views=ids,gpu_ms=result['gpu_ms'],ts=ts)

    def evidence(self,frame,tf,speed,visual):
        self.poses[frame]=(tf.location.x,tf.location.y,math.radians(tf.rotation.yaw),speed)
        self.poses.pop(frame-30,None)
        if not visual["fresh"]:return None,[]
        source=dict(visual["sensor"],image=self.result,now=frame)
        seen=self.track.seen
        if self.track.state is None or seen not in self.poses or not 0<=frame-seen<=6:
            return source,[]
        x,y,k,conf=self.track.state
        px,py,yaw,s=self.poses[seen]
        c,b=math.cos(yaw),math.sin(yaw)
        actor=dict(id='visual_front',kind='pedestrian' if k==1 else 'vehicle',
            x=px+c*x-b*y,y=py+b*x+c*y,vx=0.,vy=0.,
            age_ms=50*(frame-seen),visible=True,score=conf,std_m=.5+.04*x)
        if self.mode=='tracks':
            from taudrive.v2.track_filter import MotionFilter
            if not hasattr(self,'motion_filter'):self.motion_filter=MotionFilter()
            visual['unfiltered']=dict(actor)
            actor=self.motion_filter.update(seen,actor)
        return source,[actor]

    def step(self,frame,speed,ts):
        import copy
        self.clock[frame]=ts
        self.clock.pop(frame-30,None)
        if self.future and self.future.done():
            self.result,self.track,self.meta=self.future.result()
            self.future=None
        snapshots=[{im.frame:im for im in q.copy()} for q in self.q]
        common=set(self.clock).intersection(*snapshots[:3]) if self.six else set(self.clock).intersection(snapshots[0])
        latest=max(common,default=-1)
        if latest>self.sent and self.future is None:
            ids=[0,1,2] if self.six and (latest%10<2 or bool(self.multi and self.track.state)) else [0]
            rear=[]
            if self.six:
                rear_frame=max(set.intersection(*(set(q) for q in snapshots[3:])),default=-1)
                if rear_frame>self.last_rear and 0<=frame-rear_frame<=6:
                    rear=[q[rear_frame] for q in snapshots[3:]]
                    self.last_rear=rear_frame
            self.track_pending=copy.deepcopy(self.track)
            self.future=self.pool.submit(self.infer,[snapshots[i][latest] for i in ids],ids,self.clock[latest],rear)
            self.sent=latest
        fresh=0<=frame-self.result<=6 and self.result>=0 and time.monotonic_ns()-self.meta['ts']<=300000000
        pkt=next((r for r in reversed(self.radar.copy()) if r.frame==self.result),None)
        return dict(self.meta,frame=self.result,fresh=fresh,hits=self.track.hits,
                    latest=[max(i,default=-1) for i in snapshots],state=self.track.state,mode=self.mode,
                    radar_frame=None if pkt is None else pkt.frame, radar_n=None if pkt is None else len(pkt))

    def close(self):
        self.pool.shutdown(wait=True)
        self.stream.close()
        self.sock.close()
