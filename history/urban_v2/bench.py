"""MKZ system identification only. Never imported by the driving client."""
from world_setup import *
from scripts.v2.visual import RIG
import json,sys,gzip
from pathlib import Path
from collections import deque
dst=Path(os.environ['BASE'])/'records'/'bench'
dst.mkdir(exist_ok=True)
def dot(a,b):return a.x*b.x+a.y*b.y+a.z*b.z
def rig(w,v,actors):
    queues=[]
    for x,y,yaw in RIG+((2.4,0,0),):
        radar=x==2.4
        bp=w.get_blueprint_library().find('sensor.other.radar' if radar else 'sensor.camera.rgb')
        for k,u in (dict(range=65,points_per_second=12000,vertical_fov=10,horizontal_fov=60) if radar else dict(image_size_x=384,image_size_y=216,fov=70)).items():bp.set_attribute(k,str(u))
        a=w.spawn_actor(bp,carla.Transform(carla.Location(x=x,y=y,z=.8 if radar else 1.6),carla.Rotation(yaw=yaw)),attach_to=v)
        actors.append(a)
        q=deque(maxlen=5)
        a.listen(q.append)
        queues.append(q)
    return queues
def batch(w,mode,role):
    out=dst/(mode+str(role)+'.json.gz')
    if out.exists():return
    points=w.get_map().get_spawn_points()
    ids=[18,20,19,107,109,290,86,88]
    ids=ids[role:]+ids[:role]
    actors=[]
    try:
        cars=[]
        for i in ids:
            car=w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),points[i])
            actors.append(car)
            cars.append(car)
        q=rig(w,cars[0],actors)
        for _ in range(12):w.tick()
        p=cars[0].get_physics_control()
        meta=dict(mass=p.mass,steering=[[t.x,t.y] for t in p.steering_curve],gear_switch=p.gear_switch_time,auto=p.use_gear_autobox,gears=[str(g) for g in p.forward_gears],wheels=[str(g) for g in p.wheels],ids=ids)
        assert p.use_gear_autobox
        rows=[]
        for j in range(7*2*13 if mode=='steer' else 290):
            line=[]
            for i,v in enumerate(cars):
                t=v.get_transform()
                f=t.get_forward_vector()
                speed=dot(v.get_velocity(),f)
                u=0.
                pedal=0.
                nominal=0
                if mode=='steer':
                    nominal=(j//26+1)*2
                    u=([.01,.025,.05,.08,.13,.21,.32,.46][i]+.005*role)*(1 if j%26<13 else -1)
                    # Constant-speed steering bench only. Accel observations here never enter the pedal map.
                    v.set_target_velocity(f*nominal)
                elif mode=='gas':
                    pedal=[.19,.3,.42,.5,.6,.7,.8,.95][i]+.015*role
                    if speed>15.7 or t.location.distance(points[ids[i]].location)>130:pedal=-.15
                elif mode=='brake':
                    pedal=.85 if j<166 and not any(r[i][2]<0 for r in rows[-1:]) and speed<15 else -([.012,.025,.05,.08,.12,.16,.21,.28][i]+.003*role)
                elif mode=='sweep':
                    nominal=2+2*((j//36)%7)
                    pedal=[-.25,-.12,-.05,0,.28,.48,.68,.88][i]+.01*role
                    v.set_target_velocity(f*nominal)
                v.apply_control(carla.VehicleControl(throttle=max(0.,pedal),brake=max(0.,-pedal),steer=u))
                line.append([j,nominal,pedal,u,speed])
            w.tick()
            for i,v in enumerate(cars):
                tf=v.get_transform()
                f=tf.get_forward_vector()
                a=v.get_acceleration()
                vel=v.get_velocity()
                angle=math.radians(sum(v.get_wheel_steer_angle(k) for k in [carla.VehicleWheelLocation.FL_Wheel,carla.VehicleWheelLocation.FR_Wheel])/2) if mode=='steer' else None
                line[i].extend([dot(vel,f),dot(a,f),v.get_control().gear,angle,tf.rotation.pitch,v.get_angular_velocity().z,dot(a,tf.get_right_vector())])
            rows.append(line)
        meta['sensor_frames']=[q0[-1].frame for q0 in q]
        out.write_bytes(gzip.compress(json.dumps([meta,rows],allow_nan=False).encode()))
        print(mode,role,np.round(np.max(np.asarray(rows,dtype=float)[:,:,5],axis=0),2),flush=True)
    finally:
        for obj in reversed(actors):
            if hasattr(obj,'stop'):obj.stop()
            obj.destroy()
        w.tick()
if __name__=='__main__':
    w=prepare(connect(),'Town04',246,False)
    for role in [0,1]:
        for mode in ['gas','brake','steer','sweep']:batch(w,mode,role)
