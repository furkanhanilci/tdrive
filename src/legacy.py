"""Adapter for the unmodified archived V1.1 comparator in simulation-clock mode."""
import socket,hashlib,time,json,os,cv2
from vision import to_world

class Legacy:
    def __init__(self):
        self.sock=socket.create_connection(('127.0.0.1',19741))
        self.io=self.sock.makefile('rwb')
        r=self.call(dict(op='reset',episode_id=os.urandom(12).hex()))
        if not (r['ok'] and r['m05_loaded'] and r['m11_loaded']):raise RuntimeError('legacy reset')
    def call(self,q):
        self.io.write(json.dumps(q,allow_nan=False).encode()+b'\n')
        self.io.flush()
        return json.loads(self.io.readline())
    def close(self):
        self.io.close()
        self.sock.close()
    def step(self,n,state,kmh,tracks,road,pose,red,img,frame):
        start=time.perf_counter()
        x,y,h=pose
        v,a,ay,vy,r,g,pitch=state
        agents=[]
        for t in tracks:
            wx,wy=to_world(pose,t['x']+(1.85 if t['kind']=='vehicle' else 0),t['y'])
            vx,vy2=to_world((0,0,h),t['vx'],t['vy'])
            agents.append(dict(id=t['id'],kind='vehicle' if t['kind']=='unknown' else t['kind'],x=wx,y=wy,vx=vx,vy=vy2,visible=True,age_ms=t['age_ms'],std_m=.5,score=t['conf']))
        visual=dict(now=frame,image=frame,image_hash=hashlib.sha256(img).hexdigest(),
                    preview=cv2.resize(img[:,:,:3],(4,3),interpolation=cv2.INTER_AREA)[:,:,::-1].tolist())
        lights=[] if red is None else [dict(roi='ego_tl',color='red',lane_id='lane_ego',relevant=True)]
        req=dict(op='decide',mode='C8_tauDRIVE_Full',sim_ns=(n+1)*50_000_000,deadline_ms=50.,
                 ego=dict(x=x,y=y,yaw_rad=h,speed_mps=v,accel_mps2=a,vy_mps=-vy,yaw_rate_rps=r),
                 waypoints=[[*to_world(pose,*p),kmh/3.6] for p in road if p[0]>=0],actors=agents,
                 visual_source=visual,signals=lights,faults={})
        q=self.call(req)
        if not q.get('m15_accepted'):raise RuntimeError(('legacy_authority',q.get('m14_reason'),q.get('error')))
        return dict(seq=n,ratio=3,cmd=[q['throttle'],q['steer'],q['brake']],accepted=True,
            core_ms=1000*(time.perf_counter()-start),reason=q['m14_reason'],token=q['m22_token'],
            source=q['m22_source'],emergency=q['command_origin']=='emergency_brake',mode='legacy',action='legacy')
