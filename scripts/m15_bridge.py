"""One M15 endpoint per episode. Signed longitudinal reference, CARLA right-positive radians."""
import hashlib
from vcu import request
import struct
import time
from control import Writer

GAINS=(.15,0.,0.,.012,0.,.003)
KEYS=('speed_kp','speed_ki','speed_kd','accel_kp','accel_ki','accel_kd')


class Endpoint:
    def __init__(self,ego,world,episode,gains=GAINS):
        import carla
        self.writer=Writer(episode)
        self.ego=ego
        self.world=world
        self.last=-1
        if len(gains)!=6 or not all(math.isfinite(x) and x>=0 for x in gains):
            raise ValueError('gains')
        ego.apply_ackermann_controller_settings(carla.AckermannControllerSettings(**dict(zip(KEYS,gains))))
        deadline=time.monotonic()+1.
        while True:
            actual=ego.get_ackermann_controller_settings()
            self.gains=[getattr(actual,k) for k in KEYS]
            if all(abs(x-y)<=1e-6 for x,y in zip(gains,self.gains)):break
            if time.monotonic()>deadline:raise ValueError(('PID settings drift',gains,self.gains))
            time.sleep(.005)

    def send(self,n,d,frame):
        import carla
        if (type(frame) is not int or frame<=self.last or d['frame']!=frame or
                self.world.get_snapshot().frame!=frame or type(d['emergency']) is not bool):
            raise RuntimeError('STALE_DROP')
        brk=d['emergency']
        if brk:
            cmd=tuple(d['cmd'])
            if cmd[0]!=0 or cmd[2]!=.95 or 'vcu' in d:raise ValueError('BRK')
            payload=carla.VehicleControl(throttle=0.,steer=cmd[1],brake=.95)
            ref=d['reference']
        else:
            q=request(**d['vcu'])
            acc=q['acceleration']
            # M22's normalized tuple is a projection. The reference binds ALL five SI fields.
            cmd=(max(0.,acc)/3.5,q['steer']/.55,max(0.,-acc)/6.5)
            ref=d['reference']+'-'+hashlib.sha256(struct.pack('<5d',*q.values())).hexdigest()
            payload=carla.VehicleAckermannControl(**dict(q,acceleration=max(.0002,abs(acc))))
        auth=self.writer.send(n,d['gate_start'],cmd,not brk,receipt=ref,gen_id=frame)
        if not auth['accepted'] or auth['ratio'] is not None or tuple(auth['cmd'])!=cmd:
            raise RuntimeError(auth)
        if time.monotonic_ns()>=d['gate_start']+50_000_000:raise TimeoutError('expired dispatch')
        self.last=frame
        if brk:
            self.ego.apply_control(payload)
        else:
            self.ego.apply_ackermann_control(payload)
        sent=time.monotonic_ns()
        nxt=self.world.tick()
        c=self.ego.get_control()
        actual=[c.throttle,c.steer,c.brake]
        if (nxt!=frame+1 or not all(math.isfinite(x) for x in actual)
                or not (0<=c.throttle<=1 and abs(c.steer)<=1 and 0<=c.brake<=1)
                or c.throttle*c.brake!=0 or c.reverse
                or brk and max(abs(x-y) for x,y in zip(cmd,actual))>1e-5):
            raise RuntimeError(('M15 readback',actual,cmd))
        return dict(next_frame=nxt,writer=auth,readback=actual,m22_auth_ts=auth['issued'],
                    m15_write_ts=auth['written'],apply_ts=sent,fast_ms=(sent-d['gate_start'])/1e6,
                    interface='BRK' if brk else 'Ackermann',reference=ref,gains=self.gains)


def mkz_blueprint(world):
    # CARLA 0.9.15 Vehicle.cpp caches ApplyControl but not ApplyAckermannControl.
    # Repeating an identical BRK after a VCU frame must still reach the server.
    bp=world.get_blueprint_library().find('vehicle.lincoln.mkz_2020')
    if not bp.has_attribute('sticky_control'):
        raise RuntimeError('cannot guarantee repeated BRK')
    bp.set_attribute('sticky_control','false')
    return bp
