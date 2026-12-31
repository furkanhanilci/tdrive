"""Check rectification and disparity using synchronized RGB cameras."""
from calibrate import world
import carla,os,queue,numpy as np
from experiments.carla_extended_campaign import _select_clean_routes
client,w=world()
if os.getenv('RELOAD'):
    client.load_world(os.environ['RELOAD'])
    client,w=world()
settings=w.get_settings()
settings.no_rendering_mode=False
w.apply_settings(settings)
bp=w.get_blueprint_library()
start=_select_clean_routes(w,8)[0][1]
wp=w.get_map().get_waypoint(start.location)
actors=[]
try:
    ego=w.spawn_actor(bp.find("vehicle.lincoln.mkz_2020"),start)
    actors.append(ego)
    tf=wp.next(20.)[0].transform
    tf.location+=tf.get_right_vector()*2.5+carla.Location(z=.4)
    van=w.spawn_actor(bp.find("vehicle.mercedes.sprinter"),tf)
    actors.append(van)
    van.set_simulate_physics(False)
    qs=[]
    for y in (0.,.8):
        cam=bp.find('sensor.camera.rgb')
        for k,v in dict(image_size_x=384,image_size_y=216,fov=70,sensor_tick=.05).items():cam.set_attribute(k,str(v))
        sensor=w.spawn_actor(cam,carla.Transform(carla.Location(x=.8,y=y,z=1.6)),attach_to=ego)
        actors.append(sensor)
        q=queue.Queue()
        sensor.listen(q.put)
        qs.append(q)
    for i in range(70):
        ego.apply_control(carla.VehicleControl(brake=1.))
        if i in (25,40,55):
            pose=wp.next({25:7.,40:12.,55:15.}[i])[0].transform
            pose.location.z+=.25
            ego.set_transform(pose)
        w.tick()
        if i in (24,39,54,69):
            pairs=[]
            for q in qs:
                packet=q.get(timeout=4)
                while not q.empty():packet=q.get()
                pairs.append((packet.frame,np.frombuffer(packet.raw_data,np.uint8).reshape(216,384,4)))
            print(i,[p[0] for p in pairs])
            if pairs[0][0]==pairs[1][0]:np.save('outputs/v2/vision/pair%d.npy'%i,np.stack([p[1] for p in pairs]))
finally:
    for a in reversed(actors):a.destroy()
    w.tick()
