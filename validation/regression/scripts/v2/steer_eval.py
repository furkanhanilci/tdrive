"""Symmetric steering sweep on a dedicated CARLA test world."""
from calibrate import world
import carla,json,math
from pathlib import Path
c,w=world()
if not w.get_map().name.endswith('Town04'):
    c.load_world('Town04')
    c,w=world()
m=w.get_map()
bp=w.get_blueprint_library().find('vehicle.lincoln.mkz_2020')
samples=[]
for sign in (1,-1):
    for speed in (2.,3.5,5.):
        cars=[]
        try:
            for i,idx in enumerate((1,6,11,16,31,36,41,26,46,51,56)):
                tf=m.get_spawn_points()[idx]
                car=w.spawn_actor(bp,tf)
                cars.append(car)
            for j in range(22):w.tick()
            for j in range(15):
                for i,car in enumerate(cars):
                    tf=car.get_transform()
                    vec=tf.get_forward_vector()
                    car.set_target_velocity(carla.Vector3D(x=speed*vec.x,y=speed*vec.y,z=0))
                    car.apply_control(carla.VehicleControl(steer=sign*(i+1)*.05,manual_gear_shift=True,gear=1))
                w.tick()
                if j<8:continue
                for i,car in enumerate(cars):
                    angle=math.radians(sum(car.get_wheel_steer_angle(k) for k in
                        [carla.VehicleWheelLocation.FL_Wheel,carla.VehicleWheelLocation.FR_Wheel])/2)
                    vel=car.get_velocity()
                    samples.append([sign,speed,(i+1)*.05,j,angle,math.hypot(vel.x,vel.y)])
        finally:
            for car in cars:car.destroy()
            w.tick()
Path('outputs/v2/steer_sweep.json').write_text(json.dumps(samples))
