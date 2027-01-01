"""Common labelled scenes for the offline module comparisons. Exploration towns only, never used for training or tuning.
The simulator's own traffic driver drives among traffic. Inputs keep the runner's format, truth goes to a separate file.
usage: record_scenes.py OUT TOWN FIRST_SEGMENT LAST_SEGMENT"""
import sys,math,json,time,queue,collections,random,numpy as np
from pathlib import Path
from world_setup import carla,connect,prepare
from rig import RIG
from m15_bridge import mkz_blueprint
from ego_motion import acceleration
from generation import nav
from continuous_smoke import Sparse
OUT,TOWN,A,B=Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
assert TOWN in('Town03','Town04','Town05','Town10HD')
W=carla.WeatherParameters
SKY=[('kuru',W.ClearNoon),('yagmur',W.HardRainNoon),('parlama',W(cloudiness=5.,sun_altitude_angle=12.,sun_azimuth_angle=20.)),('alacakaranlik',W(cloudiness=20.,sun_altitude_angle=1.)),('gece',W(cloudiness=10.,sun_altitude_angle=-25.))]
SCENES,GAP,WARM=10,8,8     # scenes per segment, camera frames (0.5 s) between scenes, warm-up frames
pose=lambda a:(a.get_location().x,a.get_location().y,math.radians(a.get_transform().rotation.yaw))
def row(a):
    v,e,t=a.get_velocity(),a.bounding_box.extent,a.get_transform()
    return [a.id,*pose(a),t.location.z,v.x,v.y,e.x,e.y,e.z]
def segment(c,w,k):
    rng=random.Random(1000*k+len(TOWN)+ord(TOWN[5]));name,sky=SKY[k%5];w.set_weather(sky);items=[];out=OUT/TOWN/f'{k:02d}_{name}'
    tm=c.get_trafficmanager(28950);tm.set_synchronous_mode(True);tm.set_random_device_seed(rng.randrange(10**6));tm.set_global_distance_to_leading_vehicle(2.5)
    m=w.get_map();P=m.get_spawn_points();rng.shuffle(P);lib=w.get_blueprint_library();night=name in('gece','alacakaranlik')
    try:
        ego=w.spawn_actor(mkz_blueprint(w),P[0]);items.append(ego);cars=[];walk=[]
        near=sorted(P[1:],key=lambda p:p.location.distance(P[0].location))[:45]
        kinds=[b for b in lib.filter('vehicle.*') if b.id!=ego.type_id]
        for p in near:
            a=w.try_spawn_actor(rng.choice(kinds),p)
            if a:items.append(a);cars.append(a)
        for _ in range(60):
            l=w.get_random_location_from_navigation()
            if l is None or l.distance(P[0].location)>120:continue
            l.z+=.6;a=w.try_spawn_actor(rng.choice(lib.filter('walker.pedestrian.*')),carla.Transform(l))
            if a:items.append(a);walk.append(a)
        w.tick()
        for a in [ego]+cars:
            a.set_autopilot(True,28950)
            if night:a.set_light_state(carla.VehicleLightState(carla.VehicleLightState.Position|carla.VehicleLightState.LowBeam))
        for a in cars[::6]:a.set_autopilot(False,28950);a.apply_control(carla.VehicleControl(hand_brake=True,brake=1.))
        blocked=sorted(cars[::6],key=lambda a:a.get_location().distance(ego.get_location()))
        tm.auto_lane_change(ego,True);tm.vehicle_percentage_speed_difference(ego,0.)
        for a in walk:
            h=rng.uniform(0,2*math.pi);a.apply_control(carla.WalkerControl(direction=carla.Vector3D(math.cos(h),math.sin(h),0.),speed=rng.choice([0.,1.,1.4])))
        cams,Q=[],[]
        for i,(x,y,yaw) in enumerate(RIG+((2.4,0,0),RIG[0])):
            kind=['camera.rgb']*6+['other.radar','camera.instance_segmentation'];bp=lib.find('sensor.'+kind[i])
            o=dict(range=65,points_per_second=12000,vertical_fov=10,horizontal_fov=60) if i==6 else dict(image_size_x=960 if i in(0,7) else 384,image_size_y=540 if i in(0,7) else 216,fov=70,sensor_tick=.5)
            o={**CAMERA.get(i,{}),**o}
            for a,v in o.items():bp.set_attribute(a,str(v))
            s=w.spawn_actor(bp,carla.Transform(carla.Location(x=x,y=y,z=.8 if i==6 else 1.6),carla.Rotation(yaw=yaw)),attach_to=ego);q=queue.Queue();s.listen(q.put);items.append(s);Q.append(q);cams.append(s)
        hist,clip,log,radar=[],[],[],None;need=WARM+SCENES*GAP+9;last=None;t0=time.time()
        while len(clip)<need:
            f=w.tick();first_frame=f if not hist else first_frame;radar=Q[6].get(timeout=10)
            while radar.frame<f:radar=Q[6].get(timeout=10)
            v,a=ego.get_velocity(),ego.get_acceleration();x,y,h=pose(ego)
            if len(hist)%200==199 and blocked:blocked.pop(0).set_autopilot(True,28950)     # a stopped queue leaves after a while
            hist.append([x,y,h,v.x,v.y,*acceleration([r[3:5] for r in hist[-10:]]+[[v.x,v.y]])])
            due=last is None and len(hist)>=31 or last is not None and f==last+10
            first=None
            if last is None:
                try:first=Q[0].get(timeout=.05)
                except queue.Empty:continue
                if len(hist)<31:
                    for i in(1,2,3,4,5,7):Q[i].get(timeout=10)
                    continue
            elif not due:continue
            im=[first if first is not None and i==0 else Q[i].get(timeout=10) for i in(0,1,2,3,4,5,7)]
            if {q.frame for q in im}!={f}:raise RuntimeError(('kamera karesi',f,[q.frame for q in im]))
            last=f;A_=[np.frombuffer(q.raw_data,np.uint8).reshape(q.height,q.width,4).copy() for q in im];C,Z=math.cos(h),math.sin(h);ctl=ego.get_control();tl=ego.get_traffic_light()
            clip.append(dict(frame=f,hist=np.array(hist[-31::2]),radar=np.frombuffer(bytes(radar.raw_data),np.float32),a=a.x*C+a.y*Z,r=math.radians(ego.get_angular_velocity().z),vy=v.y*C-v.x*Z,pitch=ego.get_transform().rotation.pitch,gear=ctl.gear,last_u=ctl.throttle-ctl.brake,**{f'arr_{i}':A_[i] for i in range(6)}))
            wp=m.get_waypoint(ego.get_location());lane=[wp]
            while len(lane)<70:
                n=lane[-1].next(1.)
                if not n:break
                yy=lane[-1].transform.rotation.yaw;lane.append(min(n,key=lambda z:abs((z.transform.rotation.yaw-yy+180)%360-180)))
            log.append(dict(frame=f,ego=row(ego),tags=[a.type_id for a in cars+walk],actors=[row(a) for a in cars+walk],inst=A_[6][:,:,:3],lane=np.array([[z.transform.location.x,z.transform.location.y,z.is_junction] for z in lane]),light=str(tl.get_state()) if tl else 'None'))
        T=np.array([h[:2] for h in hist]);keep=[T[0]]
        for p in T:
            if math.hypot(*(p-keep[-1]))>=5:keep.append(p)
        wp=m.get_waypoint(ego.get_location())
        for _ in range(30):
            n=wp.next(5.)
            if not n:break
            wp=n[0];keep.append(np.array([wp.transform.location.x,wp.transform.location.y]))
        sp=Sparse([(float(p[0]),float(p[1])) for p in keep]);n=at=still=0;before=None
        for j in range(WARM+3,WARM+SCENES*GAP,GAP):
            g=log[j]['frame'];end=g-first_frame+1
            # The target moves on while the car passes it, as in the live runner.
            for q in hist[at:end]:target=sp.target(g,[float(z) for z in q[:3]])
            at=end
            try:nav(target,g)
            except ValueError:continue
            # At most two scenes of one standstill.
            here=clip[j]['hist'][-1][:2];still=still+1 if before is not None and math.hypot(*(here-before))<2. else 0;before=here
            if still>1:continue
            d=out/f'{j:03d}';d.mkdir(parents=True)
            for age,q in((0,j),(10,j-1),(20,j-2),(30,j-3)):np.savez(d/f'scene_occluded_ped_{age}.npz',**clip[q],command=nav(target,g)[2] if age==0 else 0)
            fut=log[j:j+9]
            np.savez_compressed(d/'truth.npz',inst=fut[0]['inst'],lane=fut[0]['lane'],ego=np.array([q['ego'] for q in fut]),actors=np.array([q['actors'] for q in fut]),tags=np.array(fut[0]['tags']))
            json.dump(dict(town=TOWN,segment=k,sky=name,frame=g,light=fut[0]['light'],navigation=target,road=int(m.get_waypoint(carla.Location(*fut[0]['ego'][1:3],fut[0]['ego'][4])).road_id)),open(d/'meta.json','w'));n+=1
        print(TOWN,k,name,'sahne',n,'arac',len(cars),'yaya',len(walk),'yol m',round(float(np.linalg.norm(np.diff(T,axis=0),axis=1).sum())),round(time.time()-t0),'s',flush=True)
    finally:
        for s in items[::-1]:
            if hasattr(s,'stop'):s.stop()
        for a in items:
            if a.type_id.startswith('vehicle'):a.set_autopilot(False,28950)
        tm.set_synchronous_mode(False);c.apply_batch([carla.command.DestroyActor(a) for a in items[::-1]]);w.tick()
CAMERA={}
if __name__=='__main__':
    c=connect();c.set_timeout(25.);w=prepare(c,TOWN+('_Opt' if TOWN=='Town10HD' else ''),307,False)
    for k in range(A,B):
        try:segment(c,w,k)
        except Exception as e:
            import traceback;traceback.print_exc();print(TOWN,k,"HATA",repr(e)[:200],flush=True)
