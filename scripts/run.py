"""CARLA simulation harness. Scoring and stimulus objects stay on this side of IPC."""
import gzip,json,sys,time,socket,traceback
from pathlib import Path
from stimulus import *
from course import lights
from sensors import *
from frame_bus import FrameBus
def call(f,msg,streams=()):
    f.write(json.dumps(msg,allow_nan=False).encode()+b'\n')
    for buf in streams:f.write(buf)
    f.flush()
    r=json.loads(f.readline())
    if 'error' in r:raise RuntimeError(r['error'])
    return r

def sparse(start,path):
    # Only navigation goals at roughly 50 m spacing. No lane tangent or route slice is exported.
    x=start.location
    f=start.get_forward_vector()
    r=start.get_right_vector()
    goals=[]
    for idx in np.linspace(0,len(path)-1,1+int(round((len(path)-1)*2/50)))[1:]:
        v=path[round(idx)].location-x
        goals.append([v.x*f.x+v.y*f.y,v.x*r.x+v.y*r.y])
    return goals

def episode(w,j,items,rows,m):
    bp=w.get_blueprint_library()
    start,path=road(w,j['index'],j['length'])
    ego=w.spawn_actor(bp.find('vehicle.lincoln.mkz_2020'),start)
    items.append(ego)
    if j['sc']=='low_grip':
        phys=ego.get_physics_control()
        wh=phys.wheels
        for wheel in wh:wheel.tire_friction=1.1
        phys.wheels=wh
        ego.apply_physics_control(phys)
    m['friction']=[w.tire_friction for w in ego.get_physics_control().wheels]
    for b,key in [('sensor.other.collision','contacts'),('sensor.other.lane_invasion','lanes')]:
        m[key]=[]
        s=w.spawn_actor(bp.find(b),carla.Transform(),attach_to=ego)
        items.append(s)
        s.listen(lambda e,key=key:m[key].append(e.frame))
    traffic=Traffic(w,items,j['sc'],path,j['seed'])
    sensors=Sensors(w,ego,items)
    lines=lights(w,path)
    light=None
    if j['sc']=='signal':
        ds,light,line=next(z for z in lines if z[0]>45)
        light.freeze(True)
        light.set_state(carla.TrafficLightState.Red)
        m['signal_distance']=ds
    m.update(red_line=0,signal_valid=False)
    last={}
    coords=np.array([[p.location.x,p.location.y] for p in path])
    goals=sparse(start,path)
    m.update(goals=goals,path=coords.tolist(),finish=False,progress=0.)
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as sock:
        sock.connect(os.environ.get('DRIVE_SOCKET','.local/drive3.sock'))
        with sock.makefile('rwb') as f:
            hello=call(f,dict(arm=j['arm'],kmh=j['k'],off=j['off'],goals=goals))
            assert hello['ok']
            m['profile']=hello['profile']
            m['controller']=hello['revision']
            if os.environ.get('REQUIRED_DRIVE') and hello['revision']!=os.environ['REQUIRED_DRIVE']:
                raise RuntimeError('stale controller')
            for _ in range(12):frame=w.tick()
            bus=FrameBus(os.environ['ASTRA_SHM'],True) if os.getenv('ASTRA_SHM') else None
            starttime=time.perf_counter()
            for n in range(620):
                if light is not None and n==260:light.set_state(carla.TrafficLightState.Green)
                traffic.tick(n,ego)
                t=time.perf_counter()
                imgs,raw,inst=sensors.read(frame)
                tf=ego.get_transform()
                h=math.radians(tf.rotation.yaw)
                c,s=math.cos(h),math.sin(h)
                vel=ego.get_velocity()
                acc=ego.get_acceleration()
                v=math.hypot(vel.x,vel.y)
                state=[v,acc.x*c+acc.y*s,acc.y*c-acc.x*s,vel.y*c-vel.x*s,math.radians(ego.get_angular_velocity().z),ego.get_control().gear,tf.rotation.pitch]
                if bus:bus.publish(frame,imgs,raw)
                info=call(f,dict(state=state,frame=frame,radar_bytes=len(raw)),() if bus else [*(memoryview(a).cast('B') for a in imgs),raw])
                if not (info['frame']==frame and info['accepted'] and info['seq']==n):raise ValueError('invalid writer')
                gas,steer,brake=info['cmd']
                ego.apply_control(carla.VehicleControl(throttle=gas,brake=brake,steer=steer,manual_gear_shift=info['ratio'] is not None,gear=info['ratio'] or 0))
                info['applied_ns']=time.monotonic_ns()
                wall=1000*(time.perf_counter()-t)
                pos=position(ego)
                dist=np.linalg.norm(coords-pos[:2],axis=1)
                ix=int(dist.argmin())
                m['progress']=max(m['progress'],ix*100./(len(path)-1))
                mask=inst[:,:,2]
                lamps=[]
                for _,actor,stop in lines:
                    u=stop.get_forward_vector()
                    diff=ego.get_location()+tf.get_forward_vector()*ego.bounding_box.extent.x-stop.location
                    value=diff.x*u.x+diff.y*u.y
                    state_name=str(actor.get_state())
                    lamps.append([actor.id,state_name,value])
                    if last.get(actor.id,value)<0<=value and state_name=='Red':m['red_line']+=1
                    last[actor.id]=value
                    if light is not None and actor.id==light.id and state_name=='Red' and -60<=value<=-20 and (mask==7).sum()>0:m['signal_valid']=True
                rows.append(dict(lights=lamps,state=state,pose=pos,wall=wall,truth=traffic.truth(),info=info,
                                 cte=float(dist[ix]),ped_px=int((mask==12).sum()),van_px=int((mask==15).sum()),lamp_px=int((mask==7).sum())))
                frame=w.tick()
                if dist[-1]<5:
                    m['finish']=True
                    break
            if bus:bus.close()
            m.update(elapsed=time.perf_counter()-starttime,frames=len(sensors.frames),streams=7)
def campaign(group,jobs):
    dest=Path('records')/group
    dest.mkdir(exist_ok=True)
    for j in jobs:
        name=rid(j)
        file=dest/(name+'.json.gz')
        if file.exists():continue
        items=[];rows=[];m=dict(job=j,id=name)
        try:
            w=prepare(connect(),j['town'],j['seed'],False)
            episode(w,j,items,rows,m)
        except Exception as e:
            traceback.print_exc()
            m['error']=repr(e)
        finally:
            if items:
                try:
                    if j['sc']=='signal':w.freeze_all_traffic_lights(False)
                    discard(w,items)
                except Exception as e:
                    traceback.print_exc()
                    m['error']=m.get('error','')+' cleanup '+repr(e)
            with gzip.open(file,'xt',compresslevel=2) as f:json.dump([m,rows],f,allow_nan=False)
        print(name,len(rows),m.get('progress'),len(m.get('contacts',[])),len(m.get('lanes',[])),flush=True)
        if 'error' in m:break
if __name__=='__main__':
    campaign(sys.argv[1],[job(int(k),sc,arm,int(idx),town,off) for arg in sys.argv[2:] for town,idx,k,sc,arm,*off in [arg.split(':')]])
