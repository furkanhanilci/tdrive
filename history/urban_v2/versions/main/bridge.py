"""Dedicated loopback simulation bridge. No CARLA actor API."""
import socketserver,sys,os,json,time,gc,math,traceback
from dynamic import Actuator,Lateral,track,local_path,curve_target,tactical,idm,sat,np
from taudrive.runtime import guardian as m22
from taudrive.vehicle import writer as m15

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
        self.g=m22.Guardian('urban',rid)
        self.w=m15.Writer(guardian=self.g,calibration=m15.Calibration(.55,3.5,6.5),clock_ns=time.monotonic_ns,
                    current_cycle=lambda:self.c,split='carla',source_version='urban',mode='return')
        self.number=0
    def send(self,n,t,cmd,primary):
        if n!=self.number:raise ValueError('out-of-order command')
        self.number+=1
        ref=f'checked:{n}'
        self.c=m22.Cycle(self.g,n,n,t,t+49_000_000,t+50_000_000,ref,ref)
        val=m22.ControlResult(n,ref,tuple(map(float,cmd)),time.monotonic_ns(),True)
        auth=m22.authorize(self.c,val if primary else None,time.monotonic_ns(),m22.Evidence(True,None if primary else val))
        w=self.w.write_once(auth,auth.command,self.c)
        return dict(cmd=w.sent,accepted=w.accepted,source=auth.source,token=w.token,issued=auth.issued_ns,
                    written=w.time_ns,reason=w.reason,seq=n)
class Controller:
    def __init__(self,learned=None):
        self.lat=Lateral()
        self.net=learned
    def reset(self,rid,arm,off):
        self.arm=arm
        self.off=set(off)
        self.writer=Writer(rid)
        self.act=Actuator()
        if self.net:self.net.reset()
        self.prev=0.
    def decide(self,q):
        ts=q['ts']
        v,a,ay,vy,r,gear,pitch=q['state']
        actors=q['tracks']
        pose=q['pose']
        target=q['kmh']/3.6
        assert q['kmh'] in (40,50)
        t0=time.monotonic_ns()
        path=local_path(q['wps'],pose)
        full=self.arm=='full'
        classic=self.arm=='classic'
        gap,lead,mode,offset,view=hazards(actors,path,v,full and 'context' not in self.off)
        goal=min(curve_target(path,v,target),view)
        ttl=q['age']
        stale=not (0<=ttl<=300) or q['wall_age']>300
        red=q['red']
        stopping=.25*v+v*v/11-lead*lead/11
        emergency=stale or red or (gap<max(.8,stopping+.65) and v>.15)
        hold=(gap<2. and lead<.25 and v<.6)
        invalid=not(-6.5<=a<=3.5 and abs(ay)<=4. and abs(self.act.delta)<=.55)
        if not np.isfinite([v,a,ay,vy,r,pitch,*pose]).all():raise ValueError('telemetry')
        info=dict(mode=mode,gap=gap,lead=lead,age=ttl,cte=path[-1],view=view,goal=goal,requested=target,
                  initial_constraint=invalid,emergency=emergency,hold=hold,stale=stale,red=red,offset=offset)
        limit=3.5*math.sqrt(max(0.,1-(ay/4)**2))
        steer=0.
        delta=0.
        reason='primary'
        want=0.
        if emergency or hold:reason='shield'
        elif invalid:reason='initial_constraint'
        try:
            if not invalid and not (emergency or hold):
                want=idm(v,goal,gap,lead) if classic or "tactical" in self.off else tactical(v,goal,gap,lead,self.prev,limit)
                if full and self.net and 'learned' not in self.off:
                    choice,metrics=self.net.propose(actors,v,a,goal,want,gap,self.off)
                    info.update(metrics)
                    # A proposal cannot release a yield or enlarge the collision budget.
                    if mode in ('FOLLOW','YIELD'):choice=min(choice,want)
                    want=choice
                if abs(goal-v)<1.5:
                    # Regulate around the requested speed with continuous feedback near equilibrium.
                    want=.25*want+.75*1.2*(goal-v)
                if gap<1e3:
                    safe=math.sqrt(max(0,lead**2+6*max(0,gap-2.35)))
                    want=min(want,1.4*(safe-v),1.5*(max(0.,lead)+.8*(gap-2.35)-v))
                want=sat(want,-6.5*limit/3.5,limit)
            elif invalid and not emergency and not hold:
                # Explicit alternate stabilization, no solver call on infeasible initial state.
                want=min(2.,goal-v) if a>0 else min(1.,max(0.,goal-v))
                if gap<4:want=-3.
            if not invalid and not emergency:
                steer,delta=self.lat.command(path,v,vy,r,self.act.delta,want,classic or "lateral" in self.off,offset)
            else:
                delta=self.act.delta
                steer=math.copysign(float(np.interp(abs(delta),[0,.55],[0,.5])),delta)
            if not emergency and not invalid:
                lateral=(v+max(0.,want))**2*abs(math.tan(delta))/2.86
                joint=math.sqrt(max(0.,1-(lateral/4)**2))
                want=sat(want,-6.5*joint,3.5*joint)
            # Independent M13 rollout for a constant steering reference, including lane footprint.
            tt=.05*np.arange(1,21)
            vv=np.maximum(0,v+tt*want)
            k=math.tan(delta)/2.86
            s=np.cumsum(vv)*.05
            py,ph=track(path,s)
            span=abs(.5*k*s*s-py)+.93+2.46*abs(np.sin(k*s-ph))
            clearance=gap+lead*tt-s
            info.update(lane=float(max(span)),pred_gap=float(min(clearance)))
            if not emergency and not hold and not invalid:
                if max(span)>2.05:raise ValueError('lane')
                if min(clearance)<.25:raise ValueError('collision')
                if max((vv*vv*k/4)**2+(want/(3.5 if want>=0 else 6.5))**2)>1.00001:raise ValueError('joint')
        except ValueError as exc:
            reason='m13_'+str(exc)
            emergency=True
        self.act.delta=delta
        self.prev=0. if emergency or hold or invalid else want
        pedal=self.act.pedal(v,a,gear,want,pitch,not classic and 'adapt' not in self.off,emergency,hold)
        cmd=(max(0.,pedal),steer,max(0.,-pedal))
        info.update(reason=reason,emergency=emergency,delta_rad=delta,want=want,adapt=self.act.bias)
        answer=self.writer.send(q['n'],ts,cmd,reason=='primary')
        info.update(controller_ms=(time.monotonic_ns()-t0)/1e6)
        return dict(answer,info=info)
class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        ctl=self.server.ctl
        ready=False
        for line in self.rfile:
            try:
                q=json.loads(line)
                if q['op']=='ping':out=dict(ok=True,pid=os.getpid(),learned=bool(ctl.net),profile='urban',port=self.server.server_address[1])
                elif q['op']=='reset':
                    gc.collect()
                    ctl.reset(q['rid'],q['arm'],q['off'])
                    ready=True
                    out=dict(ok=True)
                elif q['op']=='step' and ready:out=ctl.decide(q)
                else:raise ValueError('invalid request')
                data=json.dumps(out,allow_nan=False)
            except Exception as exc:
                traceback.print_exc()
                data=json.dumps(dict(error=str(exc)))
            self.wfile.write((data+'\n').encode())
class Server(socketserver.TCPServer):
    allow_reuse_address=True
if __name__=='__main__':
    port=int(sys.argv[1])
    assert 19642<=port<=19660
    net=None
    if '--learned' in sys.argv:
        from policy import Learned
        net=Learned()
        for _ in range(12):net.propose([],7.,0.,12.,3.,40.,set())
    gc.disable()
    with Server(('127.0.0.1',port),Handler) as s:
        s.ctl=Controller(net)
        print('ready',port,flush=True)
        s.serve_forever()

