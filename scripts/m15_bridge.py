"""One M15 endpoint per episode. Signed longitudinal reference, CARLA right-positive radians."""
import math
import hashlib
from vcu import request
import struct
import time
from control import Writer

GAINS=(.15,0.,0.,.012,0.,.003)
# After raw control CARLA resets its controller to speed 0. The next Ackermann tick then
# differentiates 0 -> v into a false 4v m/s2, which decays by 0.8 per tick.
FLUSH=.8
KEYS=('speed_kp','speed_ki','speed_kd','accel_kp','accel_ki','accel_kd')


class Endpoint:
    def __init__(self,ego,world,episode,gains=GAINS):
        import carla
        self.writer=Writer(episode)
        self.ego=ego
        self.world=world
        # last: frame already simulated. issued: frame an ordinary command was tried on.
        self.last=-1
        self.issued=-1
        if len(gains)!=6 or not all(math.isfinite(x) and x>=0 for x in gains):
            raise ValueError('gains')
        self.nominal=tuple(gains)
        self.brake=0.
        self.raw=False
        self.flush=0
        self.slowing=False
        self.configure(gains)
        deadline=time.monotonic()+1.
        while True:
            actual=ego.get_ackermann_controller_settings()
            self.gains=[getattr(actual,k) for k in KEYS]
            if all(abs(x-y)<=1e-6 for x,y in zip(gains,self.gains)):break
            if time.monotonic()>deadline:raise ValueError(('PID settings drift',gains,self.gains))
            time.sleep(.005)

    def configure(self,gains):
        import carla
        self.ego.apply_ackermann_controller_settings(carla.AckermannControllerSettings(**dict(zip(KEYS,gains))))
        self.gains=list(gains)

    def speed(self):
        v=self.ego.get_velocity()
        return math.hypot(v.x,v.y)

    def release(self):
        """Hand raw braking back to Ackermann without the false reset acceleration.

        With kp=0 the pedal telescopes to -20*kd*filtered_acceleration, so one derived kd
        starts at 80% of the last raw brake and decays with the filter. Not a PID tuning.
        """
        if self.raw:
            false=4*max(self.speed(),.5)
            self.configure((*self.nominal[:3],0.,0.,min(.006,.8*self.brake/(20*false))))
            self.flush=math.ceil(math.log(max(1.,false/.5))/-math.log(FLUSH))
        elif self.flush:
            self.flush-=1
            if not self.flush:
                self.configure(self.nominal)

    def halt(self,reason,limit=200):
        """Last resort of the runner. Raw braking to rest, then the caller ends the episode."""
        log=[]
        failures=0
        while (not log or self.speed()>=.1) and len(log)<limit:
            frame=self.world.get_snapshot().frame
            d=dict(frame=frame,gate_start=time.monotonic_ns(),emergency=True,reference='HALT-'+str(frame),
                   cmd=[0.,self.ego.get_control().steer,.95])
            try:
                log.append(dict(self.send(self.writer.number,d,frame),reason=reason))
                failures=0
            except Exception:
                failures+=1
                if failures>3:raise
        return log

    def send(self,n,d,frame):
        import carla
        if (type(frame) is not int or frame<=self.last or d['frame']!=frame or
                self.world.get_snapshot().frame!=frame or type(d['emergency']) is not bool or
                # Until the tick only BRK may replace a command whose dispatch failed.
                frame<=self.issued and not d['emergency']):
            raise RuntimeError('STALE_DROP')
        brk=d['emergency']
        stop=d.get('fallback') is not None and not brk
        if brk:
            cmd=tuple(d['cmd'])
            if cmd[0]!=0 or cmd[2]!=.95 or 'vcu' in d:raise ValueError('BRK')
            payload=carla.VehicleControl(throttle=0.,steer=cmd[1],brake=.95)
            ref=d['reference']
        elif stop:
            gas,steer,want=d.get('cmd',(1.,0.,0.))
            # Zero brake only for the terminal release, never to coast at speed.
            if gas!=0 or not 0<=want<.95 or want==0 and self.speed()>=1.1 or 'vcu' in d:raise ValueError('MRC')
            brake=min(.95,max(want,self.brake-.1) if self.brake>want else min(want,self.brake+.1))
            cmd=(0.,steer,brake)
            # A fresh proxy drops a command equal to its all-zero default. gear=1 is ignored in
            # automatic mode and only makes the zero-brake release differ from that default.
            payload=carla.VehicleControl(throttle=0.,steer=steer,brake=brake,gear=1)
            ref=d['reference']
        else:
            q=request(**d['vcu'])
            acc=q['acceleration']
            # CARLA clamps its stored demand to +/-acceleration. When the request changes
            # direction, one near-zero bound empties it. Otherwise old throttle demand
            # outlives a slowing request, and old slowing demand delays the next departure.
            slowing=q['speed']<self.speed()
            bound=0. if self.slowing is not None and slowing!=self.slowing else abs(acc)
            # M22's normalized tuple is a projection. The reference binds ALL five SI fields.
            cmd=(max(0.,acc)/3.5,q['steer']/.55,max(0.,-acc)/6.5)
            asked=q
            sent=dict(q,acceleration=max(.0002,bound))
            ref=d['reference']+'-'+hashlib.sha256(struct.pack('<5d',*q.values())).hexdigest()
            payload=carla.VehicleAckermannControl(**sent)
        if brk or stop:asked=sent=dict(zip(('throttle','steer','brake'),cmd))
        auth=self.writer.send(n,d['gate_start'],cmd,not (brk or stop),receipt=ref,gen_id=frame)
        if not auth['accepted'] or auth['ratio'] is not None or tuple(auth['cmd'])!=cmd:
            raise RuntimeError(auth)
        if time.monotonic_ns()>=d['gate_start']+50_000_000:raise TimeoutError('expired dispatch')
        self.issued=frame
        if brk or stop:
            # Sticky state is per client proxy, not the simulator actor. A new
            # proxy prevents suppressing BRK after an intervening VCU frame.
            self.world.get_actor(self.ego.id).apply_control(payload)
        else:
            self.release()
            self.ego.apply_ackermann_control(payload)
        # Commands are asynchronous RPCs and tick() can overtake them under sensor load.
        # One synchronous query on the same connection proves arrival before physics moves.
        for _ in range(8):
            try:active=self.ego.get_ackermann_controller_settings()
            except Exception:
                # A failed query must not hold back braking. Its readback after the tick decides.
                if not (brk or stop):raise
                active=None
            if brk or stop or all(abs(getattr(active,k)-g)<=1e-6 for k,g in zip(KEYS,self.gains)):break
            time.sleep(.0005)
        else:
            # Physics must not move under unknown gains. The frame stays open for BRK only.
            raise RuntimeError(('gains unconfirmed',self.gains,[getattr(active,k) for k in KEYS]))
        applied=time.monotonic_ns()
        # Raw braking that is already sent stays in force. An ordinary command does not.
        if not (brk or stop) and applied>=d['gate_start']+50_000_000:raise TimeoutError('expired confirmation')
        nxt=self.world.tick()
        self.last=frame
        c=self.ego.get_control()
        self.raw=brk or stop
        self.slowing=None if self.raw else slowing      # raw control resets CARLA's demand
        if self.raw:self.flush=0
        self.brake=c.brake
        actual=[c.throttle,c.steer,c.brake]
        if (nxt!=frame+1 or not all(math.isfinite(x) for x in actual)
                or not (0<=c.throttle<=1 and abs(c.steer)<=1 and 0<=c.brake<=1)
                or c.throttle*c.brake!=0 or c.reverse
                or (brk or stop) and max(abs(x-y) for x,y in zip(cmd,actual))>1e-5):
            raise RuntimeError(('M15 readback',actual,cmd))
        return dict(next_frame=nxt,writer=auth,readback=actual,m22_auth_ts=auth['issued'],
                    m15_write_ts=auth['written'],apply_ts=applied,fast_ms=(applied-d['gate_start'])/1e6,
                    interface='BRK' if brk else 'MRC' if stop else 'Ackermann',reference=ref,gains=self.gains,
                    authorised=asked,sent=sent,gains_read=active and [getattr(active,k) for k in KEYS],
                    nominal_gains=tuple(self.gains)==self.nominal)


def mkz_blueprint(world):
    return world.get_blueprint_library().find('vehicle.lincoln.mkz_2020')
