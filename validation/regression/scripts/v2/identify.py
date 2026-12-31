"""Independent step, sinusoid and combined braking inputs, controlled CARLA world."""
from calibrate import world
import carla,math,json
from pathlib import Path
c,w=world()
m=w.get_map()
out=Path('outputs/v2/identification')
out.mkdir(exist_ok=True)
def cost(t):
    wp=m.get_waypoint(t.location)
    end=wp.next(100)
    if not end:return 1e5
    p=end[0].transform
    return abs(p.rotation.yaw-t.rotation.yaw)+10*(abs(p.location.z-t.location.z)+abs(t.rotation.pitch)+abs(t.rotation.roll))
starts=sorted(m.get_spawn_points(),key=cost)
for role,tf in [('fit',starts[0]),('check',starts[1])]:
 for speed in [2.,5.,8.,11.]:
    for kind in ['step','sine','braking']:
        name=f'{role}_{kind}_{speed:.0f}'
        v=w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),tf)
        try:
            for i in range(24):w.tick()
            pc=v.get_physics_control()
            meta=dict(role=role,speed=speed,kind=kind,location=str(tf),mass=pc.mass,com=str(pc.center_of_mass),
                    wheel=[str(x) for x in pc.wheels],gear=pc.gear_switch_time,
                    steering=[[x.x,x.y] for x in pc.steering_curve],torque=[[x.x,x.y] for x in pc.torque_curve])
            rows=[]
            for i in range(245):
                t=v.get_transform()
                vel=v.get_velocity()
                a=math.radians(t.rotation.yaw)
                vx=vel.x*math.cos(a)+vel.y*math.sin(a)
                vy=vel.x*math.sin(a)-vel.y*math.cos(a)
                r=-math.radians(v.get_angular_velocity().z)
                delta=-math.radians(v.get_wheel_steer_angle(carla.VehicleWheelLocation.FL_Wheel))
                other=-math.radians(v.get_wheel_steer_angle(carla.VehicleWheelLocation.FR_Wheel))
                amp=(.12 if role=='fit' else -.09)*min(1,6/speed)
                u=amp*(math.sin((i-145)*.1) if kind=='sine' else (1 if i<182 else -.5)) if i>=145 else 0.
                gas=max(0.,min(.66,.34+.02*speed+.18*(speed-vx)))
                brake=.13 if kind=='braking' and i>=168 else 0.
                if brake:gas=0
                rows.append([i,vx,vy,r,delta,other,u,gas,brake,t.location.x,-t.location.y,-a,t.location.z])
                v.apply_control(carla.VehicleControl(throttle=gas,steer=-u,brake=brake))
                w.tick()
            (out/(name+'.json')).write_text(json.dumps([meta,rows]))
            print(name,rows[145][1],max(abs(x[3]) for x in rows))
        finally:
            v.destroy();w.tick()
