"""CARLA-only V2 trial. Ego coordinates: x forward, y left. SI units."""
from dataclasses import replace
import hashlib
import math
import json
from pathlib import Path
import numpy as np
from taudrive.control import supervisor as m13
from .jerk_filter import filter_jerk_backward, filter_jerk_forward
from .distance import get_safe_obstacle_distance, get_stopped_equivalence_factor

H=.05
N=24
T=H*np.arange(1,N+1)
ROOT=Path(__file__).resolve().parents[3]

def lateral_model(mass, wheelbase):
    """Condensed steering shooting model. TUM STM Pacejka equations with
    estimated coefficients, kinematic low speed branch and RK2 integration."""
    import casadi as ca
    z=ca.SX.sym('z',6)
    speed=ca.SX.sym('speed',N)
    target=ca.SX.sym('target')
    lf=.45*wheelbase
    lr=wheelbase-lf
    def ode(x,v):
        _,_,psi,vy,r,d=ca.vertsplit(x)
        safe=ca.fmax(3.,v)
        w=ca.fmin(1,ca.fmax(0,(v-3)/3))
        def tire(a,load):
            b=8*a
            return .85*load*ca.sin(1.32*ca.atan(b-.8*(b-ca.atan(b))))
        f=tire(d-ca.atan((vy+lf*r)/safe),mass*9.81*lr/wheelbase)*ca.cos(d)
        b=tire(ca.atan((lr*r-vy)/safe),mass*9.81*lf/wheelbase)
        rk=v*ca.tan(d)/wheelbase
        return ca.vertcat(v*ca.cos(psi)-vy*ca.sin(psi),v*ca.sin(psi)+vy*ca.cos(psi),r,
            w*((f+b)/mass-v*r)+(1-w)*(lr*rk-vy)/.12,
            w*(lf*f-lr*b)/2700+(1-w)*(rk-r)/.12,
            ca.fmin(.65,ca.fmax(-.65,(target-d)/.14)))
    states=[]
    x=z
    for i in range(N):
        x=x+H*ode(x+.5*H*ode(x,speed[i]),speed[i])
        states.append(x)
    return ca.Function('steer',[z,speed,target],[ca.horzcat(*states)])

def speed_profile(points,v,a,limit):
    """Arc grid with lateral cap, forward reachability and backward braking."""
    xy=np.asarray(points,float)[:,:2]
    if not np.isfinite(xy).all() or len(xy)<2:raise ValueError('route')
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    pos=np.arange(0,s[-1]+.001,1.)
    if len(pos)<4:return min(limit,1.)
    grid=np.array([np.interp(pos,s,col) for col in xy.T])
    yaw=np.unwrap(np.arctan2(*np.gradient(grid,axis=1)[::-1]))
    curv=np.abs(np.gradient(yaw))
    cap=np.minimum(limit,np.sqrt(2.3/np.maximum(.001,curv)))
    cap=filter_jerk_backward(float(cap[-1]),0.,-2.7,-4.,1.,cap)
    cap=filter_jerk_forward(v,min(a,2.),2.,4.,1.,cap)
    return float(min(limit,max(0.,cap[min(len(cap)-1,max(3,int(1.4*v+2)))])))

def behavior(last,clear,v,actors,red,missing):
    if missing:return 'SENSOR_DEGRADED',0.,0
    if red:return 'HOLD',0.,0
    limit=8.5
    state='CRUISE'
    for t in actors:
        if not (0<t['x']<45 and abs(t['y'])<3.4):continue
        if not t['visible'] or t['age_ms']>500:return 'OBSERVE',0.,0
        lead=max(0.,t['vx']) if t['kind']=='vehicle' else 0.
        gap=t['x']-t['envelope_m']
        closing=v-lead
        ttc=(gap-5)/closing if closing>.01 else math.inf
        room=gap+get_stopped_equivalence_factor(lead)
        margin=room-get_safe_obstacle_distance(v,1.45)
        cap=min(lead+max(-lead,margin/2),math.sqrt(max(0,5*(room-6))))
        if ttc<2 or gap<6 or t['kind']=='pedestrian':cap=0.
        if cap<limit:
            limit=cap
            state='YIELD' if cap<.1 else 'FOLLOW'
    if limit<.1:return state,0.,0
    if last in ('HOLD','OBSERVE','YIELD','SENSOR_DEGRADED') and clear<4:
        return 'HOLD',0.,clear+1
    return ('RELEASE' if v<.5 else state),limit,clear+1

def longitudinal(v,a,goal,ay):
    """Jerk-controlled shooting MPC, ramp to discrete acceleration setpoints."""
    targets=np.linspace(-5.,2.5,61)
    acc=a+np.clip(targets[:,None]-a,-6*T,6*T)
    start=np.c_[np.full(len(acc),a),acc[:,:-1]]
    jerk=(acc-start)/H
    vel=np.maximum(0.,v+np.cumsum(H*(start+acc)/2,axis=1))
    pos=np.cumsum(H*np.c_[np.full(len(vel),v),vel[:,:-1]]+H**2*start/2+H**3*jerk/6,axis=1)
    cost=np.sum(4*(vel-goal)**2+.08*acc**2+.014*jerk**2,axis=1)+8*(vel[:,-1]-goal)**2
    rho=(acc/np.where(acc<0,6.5,3.5))**2+(ay/4.)**2
    cost[np.any(rho>1,axis=1)]=np.inf
    if not np.isfinite(cost).any():raise ValueError('force_budget')
    i=cost.argmin()
    return vel[i],acc[i],pos[i]

def verify_rollout(states,snap):
    x,y,yaw=snap.ego_pose
    c,s=math.cos(yaw),math.sin(yaw)
    rows=[(snap.decision_ns,x,y,yaw)]
    for k,(dx,dy,da) in enumerate(states[:3].T,1):
        rows.append((snap.decision_ns+k*50000000,float(x+c*dx-s*dy),float(y+s*dx+c*dy),float(yaw+da)))
    digest=hashlib.sha256(repr(rows).encode()).hexdigest()
    path=m13.Path('joint:'+digest,tuple(rows))
    checked=m13.check_reference(m13.Proposal(original=path),(),replace(snap,independent=None,new_id=lambda:path.path_id))
    if not checked.accepted:raise ValueError('joint_'+str(checked.attempts[-1].reason))
    return digest

class Control:
    def __init__(self):
        raw=json.loads((ROOT/'outputs/v2/calibration.json').read_text())
        w=np.array(raw['wheels'])
        self.model=lateral_model(raw['mass'],np.linalg.norm(w[0,:2]-w[2,:2])/100)
        self.gains=json.loads((ROOT/'outputs/v2/vehicle.json').read_text())['gain']
        import os
        if os.environ.get("V2_COMPILED_STEER")=="1":
            import casadi as ca
            self.model=ca.external("steer",str(ROOT/"outputs/v2/compiled/steer.so"))
        self.bank=self.model.map(41)
        r=np.array(raw['records'])
        self.tables=[]
        for speed in range(14):
            table=[]
            for pedal in sorted(set(r[:,0])):
                valid=r[(r[:,0]==pedal)&(r[:,2]==pedal)&(r[:,1]>(74 if pedal<=0 else 26))&(r[:,3]>.2)]
                if len(valid):
                    near=valid[np.argsort(abs(valid[:,3]-speed))[:10]]
                    if abs(near[0,3]-speed)<2:
                        table.append((float(np.median(near[:,4])),pedal))
            self.tables.append(np.array(sorted(table)))
        self.reset()

    def reset(self):
        self.state='HOLD'
        self.clear=0
        self.pedal=0.
        self.info={}

    def plan(self,pts,v,a,actors,red,missing):
        self.state,limit,self.clear=behavior(self.state,self.clear,v,actors,red,missing)
        goal=speed_profile(pts,v,a,limit)
        self.info=dict(behavior=self.state,limit=limit,goal=goal,origin='route_surrogate')
        return goal

    def solve(self,ref,snap,v,vy,r,d,a,goal):
        if not ref.accepted or ref.source=='independent_brake':raise ValueError('no_reference')
        if not np.isfinite([v,vy,r,d,a,goal]).all() or not (-6.5<=a<=3.5 and abs(d)<=.55):
            raise ValueError('initial_constraint')
        samples=np.asarray(ref.path.samples)
        ts=(samples[:,0]-snap.decision_ns)*1e-9
        if ts[0]!=0 or ts[-1]<T[-1]-1e-8:raise ValueError('short_reference')
        xs,ys,angles=[np.interp(T,ts,col) for col in (samples[:,1],samples[:,2],np.unwrap(samples[:,3]))]
        goal=float(min(goal,math.hypot(xs[-1],ys[-1])/T[-1]+.7))
        if self.state in ('HOLD','YIELD','OBSERVE','SENSOR_DEGRADED'):goal=0.
        self.info.update(target=goal,ref=ref.path.path_id,ref_hash=hashlib.sha256(repr(ref.path.samples).encode()).hexdigest())
        z=[0.,0.,0.,0. if v<.12 else vy,0. if v<.12 else r,d]
        options=np.linspace(-.5,.5,41)
        def choose(speed):
            paths=np.asarray(self.bank(np.tile(np.array(z)[:,None],41),np.tile(speed[:,None],41),options[None,:])).reshape(6,41,N)
            x,y,psi,lat,yaw,steer=paths
            error=(y-ys)*np.cos(angles)-(x-xs)*np.sin(angles)
            turn=max(abs(angles))>.12
            self.info['profile']='curve' if turn else 'track'
            cost=np.mean((6 if turn else 4)*error**2+3*(psi-angles)**2+.03*lat**2,axis=1)+.3*(options-d)**2
            if hasattr(self, "route_cost"):
                cost += self.route_cost(x,y,speed)
            # Do not introduce side velocity discontinuities at standstill.
            if v < .45:
                cost += 100*options**2
            cost[np.max(abs(yaw*speed),axis=1)>4]=np.inf
            if not np.isfinite(cost).any():raise ValueError('lateral')
            return options[cost.argmin()],paths[:,cost.argmin()]
        speed,acc,_=longitudinal(v,a,goal,0.)
        u,states=choose(speed)
        speed,acc,pos=longitudinal(v,a,goal,states[4]*speed)
        states=np.asarray(self.model(z,speed,u))
        ay=np.diff(np.r_[vy,states[3]])/H+states[4]*speed
        rho=(acc/np.where(acc<0,6.5,3.5))**2+(ay/4.)**2
        if not np.isfinite(states).all() or max(rho)>1:raise ValueError('joint_limit')
        if np.max(np.hypot(states[0]-xs,states[1]-ys))>3.:raise ValueError('tracking')
        digest=verify_rollout(states,snap)
        table=self.tables[min(13,round(v))]
        if not len(table):raise ValueError('no_calibration')
        pedal=float(np.interp(acc[7],*table.T))
        if goal<.1:pedal=min(-.08,pedal)
        elif v<.05:pedal=.19
        elif goal>v+.2:pedal=max(.42,pedal)
        elif goal>v-.25:pedal=max(.35,pedal)
        pedal=min(self.pedal+.028,max(self.pedal-.025,pedal)) if goal>.1 and self.pedal>=0 else pedal
        steer=float(states[5,0])
        self.info.update(joint=digest,rho=float(max(rho)),acc=float(acc[0]),delta=steer,progress=float(pos[-1]))
        return (float(max(0.,pedal)),float(-steer/np.interp(v,[2,5,8,11],self.gains)),float(max(0.,-pedal)))
