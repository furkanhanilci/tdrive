import time,os
import guardian as m22,writer as m15,math,numpy as np
from dynamics import *
from actuator import Servo
def hazards(actors,path,v,semantic):
    best=1e4
    lead=0.
    mode='CRUISE'
    offset=0.
    view=1e4
    for p in actors:
        x=p['x']
        if x<0 or x>65:continue
        y=p['y']-float(track(path,x)[0])
        speed=p['vx']
        ped=p['kind']=='pedestrian'
        width=.38 if ped else 1.
        g=x-2.46
        t=sat(g/max(1.,v-max(speed,0)),.25,3.)
        vy=p['vy']
        crossing=vy*y<0 and abs(y)-abs(vy)*t<1.3+width
        if abs(y)<1.23+width or (crossing and (ped or abs(vy)>.65)):
            if g<best:
                best=g
                lead=0. if ped else max(0.,speed)
                mode='YIELD' if ped else 'FOLLOW'
        elif semantic and not ped and abs(y)<4.2 and abs(speed)<1.8:
            # Blind kerb: reach the visibility boundary able to stop for a lateral entry.
            view=min(view,math.sqrt(2*3.2*max(.0,g+2.)))
            offset=-math.copysign(.35*sat((34-x)/18,0,1),y)
            if mode=='CRUISE':mode='OCCLUDED'
    return best,lead,mode,offset,view

class Writer:
    def __init__(self,rid):
        self.g=m22.Guardian('V4-Astra',rid)
        self.w=m15.Writer(guardian=self.g,calibration=m15.Calibration(.55,3.5,6.5),clock_ns=time.monotonic_ns,
                    current_cycle=lambda:self.c,split='carla',source_version='V4-Astra',mode='return')
        self.number=0
    def send(self,n,t,cmd,primary,*,receipt=None,gen_id=None):
        if n!=self.number:raise ValueError('out-of-order command')
        self.number+=1
        now=time.monotonic_ns()
        t=now if receipt is None else t
        generation=n if gen_id is None else gen_id
        ratio=3 if os.getenv('ASTRA_GEAR')=='pilot3' else None
        ref=f'checked:{n}:{ratio}:{receipt}'
        self.c=m22.Cycle(self.g,n,generation,t,t+49_000_000,t+50_000_000,ref,ref)
        val=m22.ControlResult(generation,ref,tuple(map(float,cmd)),now,True)
        auth=m22.authorize(self.c,val if primary else None,now,m22.Evidence(True,None if primary else val))
        w=self.w.write_once(auth,auth.command,self.c)
        return dict(cmd=w.sent,accepted=w.accepted,source=auth.source,token=w.token,issued=auth.issued_ns,
                    written=w.time_ns,reason=w.reason,seq=n,ratio=ratio)
