"""MKZ system identification only. Never imported by the driving client."""
from world_setup import *
RIG=((.8,0,0),(.27,-.55,-55),(.27,.55,55),(-2,0,180),(-.32,-.55,-110),(-.32,.55,110))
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
