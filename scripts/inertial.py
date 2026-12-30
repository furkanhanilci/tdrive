"""Time-aligned GNSS/IMU measurements. Do not infer units from simulator pose."""
import math
import queue
import carla


class Inertial:
    def __init__(self,world,ego,spawned):
        self.queues=[]
        for sensor in ('gnss','imu'):
            bp=world.get_blueprint_library().find('sensor.other.'+sensor)
            actor=world.spawn_actor(bp,carla.Transform(),attach_to=ego)
            spawned.append(actor)
            q=queue.Queue(maxsize=64)
            actor.listen(q.put_nowait)
            self.queues.append(q)

    def sample(self,frame):
        out=[]
        for q in self.queues:
            packet=q.get(timeout=4)
            while packet.frame<frame:
                packet=q.get(timeout=4)
            if packet.frame!=frame:raise ValueError('inertial frame gap')
            out.append(packet)
        g,i=out
        values=[g.latitude,g.longitude,g.altitude,i.accelerometer.x,i.accelerometer.y,
                i.accelerometer.z,i.gyroscope.x,i.gyroscope.y,i.gyroscope.z,i.compass]
        if abs(i.timestamp-g.timestamp)>1e-5 or not all(map(math.isfinite,values)):
            raise ValueError('inertial disagreement')
        return dict(frame=frame,lla=values[:3],a_mps2=values[3:6],gyro_radps=values[6:9],compass_rad=values[-1])
