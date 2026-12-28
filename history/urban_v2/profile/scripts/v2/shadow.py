"""Bounded asynchronous RGB capture for the isolated CARLA campaign."""
import time,collections
import numpy as np

class Shadow:
    def __init__(self,world,car,actors,path):
        import carla
        self.path=path
        self.inputs=[]
        self.motion={}
        self.last=-1
        self.start=None
        for x,y,yaw,fov in ((.8,0,0,70),(.27,-.55,-55,70),(.27,.55,55,70),(-2,0,180,110),(-.32,-.55,-110,70),(-.32,.55,110,70)):
            bp=world.get_blueprint_library().find("sensor.camera.rgb")
            for k,v in dict(image_size_x=384,image_size_y=216,fov=fov,sensor_tick=.1 if x>0 else .2).items():
                bp.set_attribute(k,str(v))
            tf=carla.Transform(carla.Location(x=x,y=y,z=1.6),carla.Rotation(yaw=yaw))
            sensor=world.spawn_actor(bp,tf,attach_to=car)
            actors.append(sensor)
            q=collections.deque(maxlen=24)
            sensor.listen(q.append)
            self.inputs.append(q)

    def submit(self,frame,ts,tf,yaw,v,a,waypoints):
        self.motion[frame]=(ts,[tf.location.x,-tf.location.y,-yaw,v.x,-v.y,a.x,-a.y])
        self.motion.pop(frame-60,None)
        images=[{i.frame:i for i in q.copy()} for q in self.inputs]
        latest=[max(q,default=-1) for q in images]
        shared=set(self.motion).intersection(*images[:3])
        valid=[i for i in shared if i>self.last and all(i-j in shared for j in (10,20,30))]
        status=dict(latest=latest,submitted=None)
        if not valid:return status
        i=max(valid)
        if self.last>=0 and i-self.last<10:return status
        self.last=i
        status['submitted']=i
        rgb=np.stack([[np.frombuffer(q[k].raw_data,np.uint8).reshape(216,384,4)[:,:,2::-1]
                       for k in range(i-30,i+1,10)] for q in images[:3]])
        history=np.array([self.motion[k][1] for k in range(i-30,i+1,2)])
        tmp=self.path/'writing.npz'
        np.savez(tmp,rgb=rgb,history=history,frame=i,ts=self.motion[i][0])
        tmp.replace(self.path/'latest.npz')
        return status
