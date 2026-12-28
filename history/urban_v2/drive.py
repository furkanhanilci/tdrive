"""Fixed-step closed-loop evaluation. Only perception packets are sent to the controller."""
from world_setup import *
from bench import rig
from naked_client import TaudriveBridgeClient,collision_record,dispatch_origin
from vision import Camera,Tracker,radar_points,to_world,to_body
from pathlib import Path
import time,json,gzip,sys,traceback,hashlib,gc,cv2
cv2.setNumThreads(1)
ROOT=Path(os.environ['BASE'])
EVENTS=['clear','low_grip','lead_brake','lead_resume','cut_in','visible_ped','van_only','occluded_ped']
ARMS=['classic','core','full','v1']
def job(k=50,sc='clear',arm='core',index=18,town='Town04',off=(),seed=None,length=156):
    return dict(k=k,sc=sc,arm=arm,index=index,town=town,off=list(off),seed=seed or 200+index,length=length)
def rid(j):
    return '_'.join(map(str,[j[k] for k in ('town','index','seed','length','k','sc','arm')]+j['off']))
def position(v):
    tf=v.get_transform()
    return (tf.location.x,tf.location.y,math.radians(tf.rotation.yaw))
def road(w,idx,length):
    m=w.get_map()
    t=m.get_spawn_points()[idx]
    p=m.get_waypoint(t.location)
    pts=[]
    for i in range(length//2+1):
        pts.append(p.transform)
        p=p.next(2.)[0]
    return t,pts

class Traffic:
    def __init__(self,w,spawned,sc,road,seed):
        self.sc=sc
        self.actors=[]
        self.ped_at=None
        self.road=road
        def add(name,pos,d):
            isped=name.startswith('walker')
            bp=w.get_blueprint_library().find(name)
            if bp.has_attribute('is_invincible'):bp.set_attribute('is_invincible','false')
            if bp.has_attribute('color'):
                opts=bp.get_attribute('color').recommended_values
                bp.set_attribute('color',opts[seed%len(opts)])
            t=self.place(pos,d,.9 if isped else .25)
            a=w.spawn_actor(bp,t)
            if name.endswith('sprinter'):a.set_simulate_physics(False)
            self.actors.append(a)
            spawned.append(a)
        if sc in ('van_only','occluded_ped'):add('vehicle.mercedes.sprinter',92,2.65)
        if sc in ('occluded_ped','visible_ped'):add('walker.pedestrian.0001',97,2.85)
        if sc in ('lead_brake','lead_resume'):add('vehicle.audi.a2',48,0.)
        if sc=='cut_in':add('vehicle.audi.a2',49,3.45)
    def place(self,x,y,z):
        i=min(int(x/2),len(self.road)-1)
        t=self.road[i]
        loc=t.location+t.get_forward_vector()*(x-i*2)+t.get_right_vector()*y
        loc.z+=z
        return carla.Transform(loc,t.rotation)
    def tick(self,step,ego):
        # NPC trajectories only. The ego always receives ordinary VehicleControl.
        t=.05*step
        if self.sc.startswith('lead'):
            u=min(1.5,max(0,t-8))
            x=48+6*min(t,8)+6*u-2*u*u
            if self.sc=='lead_resume':
                r=max(0,t-13)
                x+=min(r,4)**2+8*max(0,r-4)
            self.move(x,0.,6.-4*u+(min(8.,2*max(0,t-13)) if self.sc=='lead_resume' else 0.))
        if self.sc=='cut_in':
            u=max(0,min(1,(t-6.)/2.5))
            self.move(49+5*t,3.45*(1-u*u*(3-2*u)),5.,-3.45*6*u*(1-u)/2.5)
        if self.sc in ('occluded_ped','visible_ped'):
            if self.ped_at is None and self.actors[-1].get_location().distance(ego.get_location())<31:self.ped_at=step
            if self.ped_at is not None:
                n=self.road[48].get_right_vector()
                self.actors[-1].apply_control(carla.WalkerControl(direction=carla.Vector3D(x=-n.x,y=-n.y,z=0.),speed=1.35))
    def move(self,x,y,v,vy=0.):
        # Scripted traffic only. Its actual velocity, including physics error, is visible to Doppler.
        a=self.actors[0]
        target=self.place(x,y,.12)
        d=target.location-a.get_location()
        f=target.get_forward_vector()
        n=target.get_right_vector()
        vel=f*v+n*vy
        vel.x+=min(2,max(-2,2*d.x))
        vel.y+=min(2,max(-2,2*d.y))
        a.set_target_velocity(vel)
    def truth(self):
        return [[a.type_id,*position(a),a.bounding_box.extent.x,a.bounding_box.extent.y] for a in self.actors]

def legacy_req(q,im,frame,camframe):
    x,y,h=q['pose']
    v,a,ay,vy,r,g,pitch=q['state']
    agents=[]
    for t in q['tracks']:
        wx,wy=to_world(q['pose'],t['x']+(1.85 if t['kind']=='vehicle' else 0),t['y'])
        vx,vy2=to_world((0,0,h),t['vx'],t['vy'])
        agents.append(dict(id=t['id'],kind='vehicle' if t['kind']=='unknown' else t['kind'],x=wx,y=wy,vx=vx,vy=vy2,visible=True,age_ms=0.,std_m=.5,score=t['conf']))
    visual=None
    if im is not None and q['age']<=300 and q['wall_age']<=300:
        arr=np.frombuffer(im.raw_data,np.uint8).reshape(216,384,4)
        visual=dict(now=frame,image=camframe,image_hash=hashlib.sha256(im.raw_data).hexdigest(),
                    preview=cv2.resize(arr[:,:,:3],(4,3),interpolation=cv2.INTER_AREA)[:,:,::-1].tolist())
    return dict(op='decide',mode='C8_tauDRIVE_Full',sim_ns=(q['n']+1)*50_000_000,deadline_ms=50.,observation_ns=q['ts'],
          ego=dict(x=x,y=y,yaw_rad=h,speed_mps=v,accel_mps2=a,vy_mps=-vy,yaw_rate_rps=r),
          waypoints=q['wps'],actors=agents,visual_source=visual,signals=q['signals'],faults={})

def episode(w,j,camera,bridge,dst,spawned,rows):
    key=rid(j)
    bp=w.get_blueprint_library()
    start,path=road(w,j['index'],j['length'])
    orig=bp.find('vehicle.lincoln.mkz_2020')
    veh=w.spawn_actor(orig,start)
    spawned.append(veh)
    phys=veh.get_physics_control()
    if j['sc']=='low_grip':
        wh=phys.wheels
        for wheel in wh:wheel.tire_friction=1.1
        phys.wheels=wh
        veh.apply_physics_control(phys)
    cols,lanes=[],[]
    for b,cb in [('sensor.other.collision',lambda e:cols.append(collision_record(e))),('sensor.other.lane_invasion',lambda e:lanes.append(e.frame))]:
        s=w.spawn_actor(bp.find(b),carla.Transform(),attach_to=veh)
        spawned.append(s)
        s.listen(cb)
    traffic=Traffic(w,spawned,j['sc'],path,j['seed'])
    queues=rig(w,veh,spawned)
    tracker=Tracker()
    old=j['arm']=='v1'
    ping=bridge.call(dict(op='ping'))
    assert ping.get('ok') and (ping.get('rgb_trace') if old else ping['profile']=='urban'),ping
    assert bridge.call(dict(op='reset',episode_id=key,rid=key,arm=j['arm'],off=j['off']))['ok']
    w.tick()
    friction=[x.tire_friction for x in veh.get_physics_control().wheels]
    if j['sc']=='low_grip':assert np.allclose(friction,1.1)
    poses={}
    wps=[[t.location.x,t.location.y,j['k']/3.6] for t in path]
    dest=path[-1].location
    counts=[set() for _ in queues]
    tick=time.monotonic_ns
    start_ns=tick()
    gpu=0.
    boxes=[]
    radar=np.empty((0,3))
    last=-1
    last_im=None
    age=1e6
    for n in range(620):
        traffic.tick(n,veh)
        ts=tick()
        snap=w.get_snapshot()
        frame=snap.frame
        tf=veh.get_transform()
        h=math.radians(tf.rotation.yaw)
        c,s=math.cos(h),math.sin(h)
        pos=(tf.location.x,tf.location.y,h)
        vel=veh.get_velocity()
        acc=veh.get_acceleration()
        v=math.hypot(vel.x,vel.y)
        a=acc.x*c+acc.y*s
        ay=acc.y*c-acc.x*s
        vy=vel.y*c-vel.x*s
        gear=veh.get_control().gear
        state=[v,a,ay,vy,math.radians(veh.get_angular_velocity().z),gear,tf.rotation.pitch]
        poses[frame]=(pos,v,ts)
        signals=[]
        if veh.is_at_traffic_light():
            signals.append(dict(roi='ego_tl',lane_id='lane_ego',color=str(veh.get_traffic_light_state()).lower(),relevant=True))
        data=[{im.frame:im for im in q.copy()} for q in queues]
        for k,z in enumerate(data):counts[k].update(z)
        if n>=20 and not all(counts):raise RuntimeError("rig_missing_stream "+str(list(map(len,counts))))
        common=set(poses).intersection(data[0],data[6])
        cf=max(common,default=-1)
        infer=False
        if cf>last:
            infer=True
            last_im=data[0][cf]
            boxes,gpu=camera.infer([last_im])
            radar=radar_points(data[6][cf].raw_data)
            tracker.step(cf,*poses[cf][:2],boxes,radar,'radar' not in j['off'],'mot' not in j['off'])
            last=cf
        age=(frame-last)*50 if last>=0 else 99999
        tracks=tracker.predict(frame,pos)
        idx=min(range(len(wps)),key=lambda i:(pos[0]-wps[i][0])**2+(pos[1]-wps[i][1])**2)
        q=dict(op='step',ts=ts,n=n,kmh=j['k'],pose=pos,state=state,tracks=tracks,signals=signals,
               red=any(x['color']=='red' for x in signals),wps=wps[max(0,idx-1):idx+27],age=age,
               wall_age=(tick()-poses[last][2])/1e6 if last>=0 else 99999)
        before=tick()
        if old:
            r=bridge.call(legacy_req(q,last_im,frame,last))
            good=dispatch_origin(r,ts,tick())=='m15'
            result=dict(cmd=[r['throttle'],r['steer'],r['brake']],accepted=good,
                source='primary' if good and r['m22_source']=='primary_acados' else 'alternative' if good else 'none',
                token=r.get('m22_token'),issued=r.get('authority_ns'),written=r.get('write_ns'),seq=n,
                info=dict(reason=r['m14_reason'],m13=r['m13_source'],initial_constraint=r['m14_reason']=='initial_constraint',
                          stale=age>300,controller_ms=r['timings_ms']['total']))
        else:result=bridge.call(q)
        if 'error' in result:raise RuntimeError(result)
        recv=tick()
        good=bool(result['accepted'] and result['seq']==n and result['token'] and ts<=result['issued']<=result['written']<=recv and recv-ts<=50_000_000)
        cmd=result['cmd'] if good else [0.,0.,1.]
        veh.apply_control(carla.VehicleControl(throttle=cmd[0],steer=cmd[1],brake=cmd[2]))
        end=tick()
        audit=traffic.truth()
        w.tick()
        rows.append(dict(n=n,frame=frame,pose=pos,state=state,ts=ts,applied=end,wall=(end-ts)/1e6,
                ipc=(recv-before)/1e6,source=result['source'] if good else 'failsafe',cmd=cmd,
                token=result.get('token'),info=result['info'],light=signals,truth=audit,tracks=tracks,boxes=boxes,
                camera=last,radar_n=len(radar),age=age,gpu=gpu if infer else None,wall_age=q['wall_age']))
        if veh.get_location().distance(dest)<5:break
    elapsed=(tick()-start_ns)/1e9
    final=veh.get_location().distance(dest)
    return dict(job=j,id=key,health=ping,remaining=final,goal=final<5,wall_s=elapsed,steps=len(rows),ped_at=traffic.ped_at,
                progress=max(0.,100*(1-final/start.location.distance(dest))),collisions=cols,lanes=lanes,
                streams=list(map(len,counts)),friction=friction,path=wps)
def campaign(name,jobs,port):
    assert name.replace('_','').isalnum()
    dst=ROOT/'records'/name
    dst.mkdir(exist_ok=True)
    plan=dst/'plan.json'
    if plan.exists():assert json.loads(plan.read_text())==jobs
    else:plan.write_text(json.dumps(jobs,indent=1))
    c=connect()
    for j in jobs:
        key=rid(j)
        p=dst/(key+'.json.gz')
        if p.exists():continue
        print('start',key,time.strftime('%T'),flush=True)
        rows=[]
        spawned=[]
        camera=bridge=None
        try:
            w=prepare(c,j['town'],j['seed'],False)
            camera=Camera()
            bridge=TaudriveBridgeClient(port=int(os.getenv("OLD_PORT","19647")) if j['arm']=='v1' else port)
            gc.collect()
            gc.disable()
            meta=episode(w,j,camera,bridge,dst,spawned,rows)
            gc.enable()
            z=json.dumps([meta,rows],allow_nan=False,separators=(',',':')).encode()
            p.with_suffix('.part').write_bytes(gzip.compress(z,compresslevel=2))
            p.with_suffix('.part').replace(p)
            assert all(meta['streams']),meta['streams']
            print('end',key,len(rows),round(meta['progress'],1),'peak',round(3.6*max(r['state'][0] for r in rows),1),'col',len(meta['collisions']),'lane',len(meta['lanes']),'p95',round(np.percentile([r['wall'] for r in rows],95),2),flush=True)
        except BaseException:
            (dst/(key+'.failed.'+str(time.time_ns())+'.gz')).write_bytes(gzip.compress(json.dumps([traceback.format_exc(),rows]).encode()))
            raise
        finally:
            gc.enable()
            if bridge:bridge.close()
            if camera:camera.close()
            for a in reversed(spawned):
                if hasattr(a,'stop'):a.stop()
                a.destroy()
            if spawned:w.tick()
if __name__=='__main__':
    name,port,*args=sys.argv[1:]
    jobs=[job(int(k),sc,arm,off=off) for k,sc,arm,*off in [a.split(':') for a in args]]
    campaign(name,jobs,int(port))

