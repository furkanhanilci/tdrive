"""Isolated Unix socket. Only sensor inputs, ego telemetry and sparse local navigation."""
import os,time,socketserver,json,sys,traceback,math
import numpy as np
from pathlib import Path
import hashlib

def revision():
    base=Path(__file__).resolve().parents[1]
    h=hashlib.sha256()
    for f in sorted((base/'src').glob('*.py'))+[base/'configs/map.json']:
        h.update(f.name.encode()+b'\0'+f.read_bytes())
    return h.hexdigest()
REVISION=revision()
import cv2
from frame_bus import FrameBus
from mapfree import Corridor,Lamps,occupancy
from decision import Decision
from legacy import Legacy
from vision import Detr,Camera,Tracker,radar_points,to_body
from semantic import request,infer
from planner import verify,pool
cv2.setNumThreads(1)
class Driver:
    def __init__(self,setup):
        if set(setup)!={'arm','kmh','off','goals'}:raise ValueError('input boundary')
        arm,self.speed,self.off=setup['arm'],setup['kmh'],set(setup['off'])
        available=set("vlm epistemic dit selector branch risk bev lane signal context lateral tactical adapt smooth radar mot detr".split())
        if self.off-available or (self.off and arm!='full'):raise ValueError('ablation')
        if self.speed not in (40,50):raise ValueError('target')
        if arm not in ('classic','core','full','v1'):raise ValueError(arm)
        self.goals=np.asarray(setup['goals'],float)
        if self.goals.ndim!=2 or self.goals.shape[1]!=2 or not 1<=len(self.goals)<=6 or not np.isfinite(self.goals).all() or np.any(np.linalg.norm(np.diff(np.vstack([[0.,0.],self.goals]),axis=0),axis=1)<35):raise ValueError('invalid navigation')
        self.full=arm=='full'
        self.legacy=Legacy() if arm=='v1' else None
        self.cam=Camera() if 'detr' in self.off else Detr()
        self.tracker=Tracker()
        self.ctl=Decision(os.urandom(12).hex(),arm,self.off)
        self.road=Corridor()
        from heads import LampTracker
        self.lamps=LampTracker()
        self.history=[]
        self.last=None
        self.ix=0
        self.pose=(0.,0.,0.)
        self.lastsem=self.lastpred=None
        self.scores=None
    def step(self,q,images,raw):
        if set(q)!={'state','frame','radar_bytes'}:raise ValueError('input boundary')
        frame,state=q['frame'],q['state']
        if self.last is not None and frame!=self.last+1:raise ValueError('frame order')
        self.last=frame
        n=len(self.history)
        v,a,ay,vy,r,g,pitch=state
        x,y,h=self.pose
        h+=.05*r
        self.pose=x+.05*(v*math.cos(h)-vy*math.sin(h)),y+.05*(v*math.sin(h)+vy*math.cos(h)),h
        self.history.append((self.pose,state))
        aim=to_body(self.pose,*self.goals[self.ix])
        if aim[0]<14 and self.ix+1<len(self.goals):
            self.ix+=1
            aim=to_body(self.pose,*self.goals[self.ix])
        times={}
        def timed(k,fn,*args):
            t=time.perf_counter()
            val=fn(*args)
            times[k]=[1000*(time.perf_counter()-t)]
            return val
        off=self.off
        road,support,good=timed('lane',self.road.read,images[0],self.pose,aim,'lane' not in off)
        red,lamp=timed('signal',self.lamps.step,images[0],road,v) if 'signal' not in off else (None,'off')
        boxes,_=timed('camera',self.cam.infer,images)
        times['ssd' if 'detr' in off else 'detr']=self.cam.profile
        if 'radar' in off:raw=b''
        rp=timed('radar',radar_points,raw)
        timed('mot',self.tracker.step,frame,self.pose,v,boxes,rp,'radar' not in off,'mot' not in off)
        tracks=self.tracker.predict(frame,self.pose)
        occ=timed('bev',occupancy,raw,tracks) if 'bev' not in off else dict(blind=1000.,shadow=0,occupied=0)
        # Consume current-frame trajectories only. Retain beliefs with explicit simulation age.
        pred=None
        generated=[]
        due=self.full and n%10==0 and 'dit' not in off
        tasks=[0,1] if self.full and n%10==0 and 'vlm' not in off else []
        if due or tasks:
            direction=1 if abs(aim[1]/aim[0])<.2 else (2 if aim[1]>0 else 0)
            model=timed('inference',infer,request(images,frame,self.history,direction,tasks,due))
            if tasks:self.scores,self.lastsem=model['scores'],n
            pred=model['pred']
            times.update(model['stats'])
        ep=timed('epistemic',verify,self.scores,tracks,occ,red is not None) if self.full and 'epistemic' not in off else ('DISABLED','UNKNOWN',0.)
        if pred is not None:generated=timed('pool',pool,pred,v,road)
        if self.legacy:out=self.legacy.step(n,state,self.speed,tracks,road,self.pose,red,images[0],frame)
        else:out=self.ctl.step(n,state,self.speed,tracks,road,occ,red,ep,generated)
        return dict(out,frame=frame,times=times,ep=ep,proposals=len(generated),occ=occ,red=red,lamp=lamp,
                    age=None if self.lastsem is None else (n-self.lastsem)*50,support=support,lane_fit=good,
                    tracks=tracks,pose=self.pose,boxes=boxes,aim=aim,radar=rp.tolist(),road=road.tolist(),scores=self.scores,generated=generated)
def value(x):
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x))
class Handler(socketserver.StreamRequestHandler):
    def send(self,obj):
        self.wfile.write(json.dumps(obj,default=value,allow_nan=False).encode()+b'\n')
    def handle(self):
        setup=json.loads(self.rfile.readline(2048))
        if not setup:
            self.send(dict(ok=True,pid=os.getpid(),revision=REVISION,brain=infer({})))
            return
        d=Driver(setup)
        bus=None
        try:
            self.send(dict(ok=True,revision=REVISION,profile=dict(transfer=os.getenv("ASTRA_TRANSFER"),gear=os.getenv("ASTRA_GEAR","auto"),shm=bool(os.getenv("ASTRA_SHM")),experiment="control-pilot")))
            for line in self.rfile:
                q=json.loads(line)
                if not 0<=q['radar_bytes']<=256000:raise ValueError('radar bytes')
                if os.getenv('ASTRA_SHM'):
                    if bus is None:bus=FrameBus(os.environ['ASTRA_SHM'],False)
                    imgs,raw=bus.consume(q['frame'],q['radar_bytes'])
                else:
                    imgs=[np.frombuffer(self.rfile.read(w*h*4),np.uint8).reshape(h,w,4) for w,h in [(960,540)]+[(384,216)]*5]
                    raw=self.rfile.read(q['radar_bytes'])
                result=d.step(q,imgs,raw)
                del imgs,raw
                self.send(result)
        except Exception as exc:
            traceback.print_exc()
            self.send(dict(error=str(exc)))
        finally:
            d.cam.close()
            if bus:bus.close()
            if d.legacy:d.legacy.close()
if __name__=='__main__':
    addr=os.environ.get('DRIVE_SOCKET','.local/drive3.sock')
    with socketserver.UnixStreamServer(addr,Handler) as server:
        os.chmod(addr,0o600)
        print('ready',flush=True)
        server.serve_forever()
