"""Clamp velocity only during initialization of separate bench trials, never during measurement."""
from rig import *
def experiment():
    w=prepare(connect(),'Town04',87,False)
    actors=[]
    try:
        sp=w.get_map().get_spawn_points()
        ids=[18,20,19,107,109,290,86,88]
        if "valid" in sys.argv:ids=ids[3:]+ids[:3]
        for k in ids:
            actors.append(w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),sp[k]))
        cars=actors.copy()
        q=rig(w,cars[0],actors)
        for j in range(12):w.tick()
        rows=[]
        for v in range(2,15,2):
            for car,k in zip(cars,ids):
                car.set_transform(sp[k])
                car.set_target_velocity(carla.Vector3D())
                car.set_target_angular_velocity(carla.Vector3D())
                car.apply_control(carla.VehicleControl(brake=1.))
            for _ in range(15):w.tick()
            for mode,pedals in [('gas',[.22,.34,.44,.51,.58,.68,.74,.81]),('brake',[0.,-.03,-.07,-.13,-.2,-.32,-.55,-.95]),('steer',[.01,.025,.05,.08,.12,.18,.27,.38])]:
                if "valid" in sys.argv:pedals=[p+(.004 if mode=="steer" else -.014 if mode=="brake" else .02) for p in pedals]
                for j in range(17):
                    for i,(car,num) in enumerate(zip(cars,pedals)):
                        force=.4 if j<7 or mode=='steer' else num
                        turn=0. if j<7 or mode!='steer' else num
                        if j<7:car.set_target_velocity(car.get_transform().get_forward_vector()*v)
                        car.apply_control(carla.VehicleControl(throttle=max(force,0.),brake=max(0.,-force),manual_gear_shift=True,gear=3,steer=turn))
                    w.tick()
                    if j<7:continue
                    for car,num in zip(cars,pedals):
                        tf=car.get_transform()
                        f=tf.get_forward_vector()
                        omega=math.radians(sum(car.get_wheel_steer_angle(k) for k in [carla.VehicleWheelLocation.FL_Wheel,carla.VehicleWheelLocation.FR_Wheel])/2)
                        rows.append([mode,v,num,j-7,dot(car.get_velocity(),f),dot(car.get_acceleration(),f),omega,tf.rotation.pitch,car.get_control().gear])
        assert all(q)
        s=w.get_settings()
        print(len(rows),s.max_substeps,s.max_substep_delta_time)
        with gzip.open(dst/("valid.json.gz" if "valid" in sys.argv else "calib_reset.json.gz"),'xt') as fp:json.dump(rows,fp)
    finally:
        for a in reversed(actors):
            if hasattr(a,'stop'):a.stop()
            a.destroy()
        w.tick()
if __name__=='__main__':experiment()
