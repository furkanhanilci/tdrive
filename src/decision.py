from control import *
from planner import choose
from release import Transfer
import os
from time import perf_counter
class Decision:
    def __init__(self,rid,arm,off):
        self.lat=Lateral()
        self.act=Transfer() if os.getenv('ASTRA_TRANSFER')=='1' else Servo()
        self.writer=Writer(rid)
        self.delta=self.prev=0.
        self.arm,self.off=arm,set(off)
    def step(self,n,state,kmh,tracks,corridor,occ,red,ep,proposals):
        begin=perf_counter()
        v,a,ay,vy,r,gear,pitch=state
        if kmh not in (40,50) or not np.isfinite(state).all():raise ValueError('vehicle state')
        off=self.off
        classic=self.arm=='classic'
        full=self.arm=='full'
        path=local_path(corridor,[0.,0.,0.])
        gap,lead,mode,offset,view=hazards(tracks,path,v,full and 'context' not in off)
        if red is not None and red-5<gap:gap,lead,mode=red-5,0.,'RED'
        goal=min(curve_target(path,v,kmh/3.6),view)
        stopping=.25*v+(v*v-lead*lead)/11.
        emergency=bool(gap<max(.8,stopping+.65) and v>.15)
        hold=bool(gap<2. and lead<.25 and v<.1)
        available=math.sqrt(max(0.,1-(ay/4)**2))
        want=0.
        source='safety'
        weight=0.
        reason='shield' if emergency or hold else 'primary'
        try:
            if not emergency and not hold:
                want=idm(v,goal,gap,lead) if classic or 'tactical' in off else tactical(v,goal,gap,lead,self.prev,3.5*available)
                source='rule'
                if full and 'selector' not in off:
                    want,shift,source,weight=choose(v,want,goal,self.prev,occ,ep,proposals,off)
                    offset+=sat(shift,-.2,.2)
                if abs(goal-v)<1.5:want=.25*want+.75*1.2*(goal-v)
                if gap<1e3:
                    safe=math.sqrt(max(0,lead**2+6*max(0,gap-2.35)))
                    want=min(want,1.4*(safe-v),1.5*(lead+.8*(gap-2.35)-v))
                want=sat(want,-6.5*available,3.5*available)
            steer,delta=self.lat.command(path,v,vy,r,self.delta,want,classic or 'lateral' in off,offset)
            k=math.tan(delta)/2.86
            joint=math.sqrt(max(0.,1-((v+max(0.,want))**2*k/4)**2))
            want=sat(want,-6.5*joint,3.5*joint)
            tt=.05*np.arange(1,21)
            vv=np.maximum(0.,v+tt*want)
            s=np.cumsum(vv)*.05
            py,ph=track(path,s)
            span=abs(.5*k*s*s-py)+.93+2.46*abs(np.sin(k*s-ph))
            if not emergency and not hold:
                if max(span)>2.05:raise ValueError('lane')
                if min(gap+lead*tt-s)<.25:raise ValueError('collision')
                if max((vv*vv*k/4)**2+(want/(3.5 if want>=0 else 6.5))**2)>1.00001:raise ValueError('joint')
        except ValueError as err:
            emergency=True
            reason='m13_'+str(err)
            delta=self.delta
            steer=math.copysign(inverse('steer',abs(delta),v),delta)
        self.delta=delta
        self.prev=0. if emergency or hold else want
        pedal=self.act.step(v,a,gear,want,pitch,emergency,hold,'smooth' not in off,'adapt' not in off)
        cmd=(max(0.,pedal),steer,max(0.,-pedal))
        result=self.writer.send(n,(n+1)*50000000,cmd,reason=='primary')
        if not result['accepted']:raise RuntimeError(result)
        result.update(transfer=getattr(self.act,'diag',{}),core_ms=1e3*(perf_counter()-begin),reason=reason,slack=self.act.slack,delta=delta,
                      want=want,emergency=emergency,mode=mode,gap=gap,lead=lead,weight=weight,action=source,goal=goal)
        return result
