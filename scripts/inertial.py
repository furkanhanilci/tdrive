"""Time-aligned GNSS/IMU measurements. Do not infer units from simulator pose."""
import math
import queue
import carla


NEAR=.05                # rad, more than the car turns in one frame


class Inertial:
    last=None           # compass of the frame before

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
        if abs(i.timestamp-g.timestamp)>1e-5:raise ValueError('inertial disagreement: time')
        names=['gnss']*3+['accelerometer']*3+['gyroscope']*3
        bad=[n for n,v in zip(names,values) if not math.isfinite(v)]
        # CARLA takes acos of a rounded cosine. Within 0.01 degrees of due south it can be
        # below -1 and the compass is undefined (41 of 600 frames measured, none elsewhere).
        south=not math.isfinite(values[-1])
        if south and self.last is not None and abs(self.last-math.pi)>NEAR:bad.append('compass')
        if bad:raise ValueError('inertial disagreement: '+' '.join(bad))
        if south:values[-1]=math.pi
        self.last=values[-1]
        return dict(frame=frame,lla=values[:3],a_mps2=values[3:6],gyro_radps=values[6:9],compass_rad=values[-1],
                    **(dict(compass_undefined=True) if south else {}))
