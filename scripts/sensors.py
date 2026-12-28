"""Synchronous queue barrier. Instance image is evaluator-only."""
import time,queue,carla,numpy as np
from rig import RIG
import cv2
cv2.setNumThreads(1)
class Sensors:
    def __init__(self,w,v,spawned):
        self.queues=[]
        self.frames=[]
        for i,(x,y,yaw) in enumerate(RIG+((2.4,0,0),RIG[0])):
            name=['camera.rgb']*6+['other.radar','camera.instance_segmentation']
            bp=w.get_blueprint_library().find('sensor.'+name[i])
            opts=dict(range=65,points_per_second=12000,vertical_fov=10,horizontal_fov=60) if i==6 else dict(image_size_x=960 if i in (0,7) else 384,image_size_y=540 if i in (0,7) else 216,fov=70)
            for k,val in opts.items():bp.set_attribute(k,str(val))
            a=w.spawn_actor(bp,carla.Transform(carla.Location(x=x,y=y,z=.8 if i==6 else 1.6),carla.Rotation(yaw=yaw)),attach_to=v)
            spawned.append(a)
            q=queue.Queue()
            a.listen(q.put)
            self.queues.append(q)
    def read(self,frame):
        out=[]
        until=time.monotonic()+8
        for k,q in enumerate(self.queues):
            while True:
                try:im=q.get(timeout=max(.001,until-time.monotonic()))
                except queue.Empty:raise RuntimeError(('stream_timeout',k,frame))
                if im.frame>=frame:break
            if im.frame!=frame:raise RuntimeError(('stream_gap',k,im.frame,frame))
            if k==6:out.append(bytes(im.raw_data))
            else:out.append(np.frombuffer(im.raw_data,np.uint8).reshape(im.height,im.width,4).copy())
        self.frames.append(frame)
        return out[:6],out[6],out[7]
def discard(w,items):
    for obj in reversed(items):
        if hasattr(obj,'stop'):obj.stop()
        obj.destroy()
    w.tick()
