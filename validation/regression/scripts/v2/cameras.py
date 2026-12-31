"""Bench2DriveZoo UniAD mounting, no controller authority, matched camera frames."""
from calibrate import world
import os,carla,queue,time,json,numpy as np
from pathlib import Path
rig=[(.8,0,0,70),(.27,-.55,-55,70),(.27,.55,55,70),(-2,0,180,110),(-.32,-.55,-110,70),(-.32,.55,110,70)]
c,w=world()
s=w.get_settings()
s.no_rendering_mode=False
w.apply_settings(s)
lib=w.get_blueprint_library()
origin=w.get_map().get_spawn_points()[1]
rows=[]
light=os.getenv('V2_LIGHT')=='1'
settings=[(640,352,n) for n in (3,6,6,3)] if light else [(800,450,3),(800,450,6),(1600,900,6),(1600,900,3),(800,450,6),(800,450,3)]
try:
 for trial,(width,height,n) in enumerate(settings):
    actors=[]
    try:
        v=w.spawn_actor(lib.find('vehicle.lincoln.mkz_2020'),origin)
        actors.append(v)
        qs=[]
        for x,y,yaw,fov in rig[:n]:
            bp=lib.find('sensor.camera.rgb')
            for k,val in [('image_size_x',width),('image_size_y',height),('fov',fov)]:bp.set_attribute(k,str(val))
            sensor=w.spawn_actor(bp,carla.Transform(carla.Location(x=x,y=y,z=1.6),carla.Rotation(yaw=yaw)),attach_to=v)
            actors.append(sensor)
            q=queue.Queue(maxsize=8)
            sensor.listen(q.put_nowait)
            qs.append(q)
        for i in range(84):
            v.apply_control(carla.VehicleControl(throttle=.5))
            t=time.perf_counter()
            frame=w.tick()
            images=[]
            for q in qs:
                img=q.get(timeout=8)
                while img.frame<frame:img=q.get(timeout=8)
                if img.frame!=frame:raise RuntimeError('unsynchronized')
                images.append(img)
            mid=time.perf_counter()
            if light:
                batch=np.stack([np.frombuffer(img.raw_data,np.uint8).reshape(height,width,4) for img in images])
            else:
                batch=np.stack([np.frombuffer(img.raw_data,np.uint8).reshape(height,width,4)[:,:,2::-1] for img in images])
            end=time.perf_counter()
            if i>=12:
                rows.append([trial,n,width,frame,(mid-t)*1e3,(end-mid)*1e3,(end-t)*1e3,len(set(img.timestamp for img in images)),float(batch[:,::50,::50].std())])
        print(trial,n,width,np.percentile(np.array(rows[-72:])[:,4:7],[50,95],axis=0))
        Path('outputs/v2/cameras_light.json' if light else 'outputs/v2/cameras.json').write_text(json.dumps(rows))
    finally:
        for a in reversed(actors):
            if a.type_id.startswith('sensor'):a.stop()
            a.destroy()
        w.tick()
finally:
 s.no_rendering_mode=True
 w.apply_settings(s)
