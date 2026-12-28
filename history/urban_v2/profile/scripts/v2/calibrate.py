import os,json,math,carla
from pathlib import Path
def world():
    c=carla.Client('127.0.0.1',int(os.environ['V2_PORT']))
    c.set_timeout(40)
    w=c.get_world()
    s=w.get_settings()
    s.synchronous_mode=True
    s.no_rendering_mode=True
    s.fixed_delta_seconds=.05
    w.apply_settings(s)
    w.tick()
    return c,w

if __name__=='__main__':
    c,w=world()
    m=w.get_map()
    bp=w.get_blueprint_library().find('vehicle.lincoln.mkz_2020')
    def cost(t):
        wp=m.get_waypoint(t.location)
        end=wp.next(85)
        if not end:return 10000
        p=end[0].transform
        return abs(p.rotation.yaw-t.rotation.yaw)+5*(abs(p.location.z-t.location.z)+abs(t.rotation.pitch))
    start=min(m.get_spawn_points(),key=cost)
    records=[]
    for pedal in [.15,.22,.28,.34,.4,.5,.6,.75,-.08,-.15,-.25,-.4,-.6,0]:
        v=w.spawn_actor(bp,start)
        try:
            for i in range(20):w.tick()
            pc=v.get_physics_control()
            wheels=[(x.position.x,x.position.y,x.max_steer_angle) for x in pc.wheels]
            for i in range(170):
                p=pedal if pedal>0 or i>=70 else .65
                v.apply_control(carla.VehicleControl(throttle=max(0.,p),brake=max(0.,-p)))
                w.tick()
                t=v.get_transform()
                vel=v.get_velocity()
                speed=math.hypot(vel.x,vel.y)
                acc=v.get_acceleration()
                a=math.radians(t.rotation.yaw)
                records.append([pedal,i,p,speed,acc.x*math.cos(a)+acc.y*math.sin(a),t.rotation.pitch])
                if speed>13 or t.location.distance(start.location)>75:break
            print(pedal,i,speed)
        finally:
            v.destroy()
            w.tick()
    Path('outputs/v2/calibration.json').write_text(json.dumps(dict(blueprint=bp.id,mass=pc.mass,wheels=wheels,records=records),allow_nan=False))
