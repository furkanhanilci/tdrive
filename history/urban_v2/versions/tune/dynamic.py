"""CARLA research actuator and trajectory control. All local y and angles are right positive."""
import math,json,time
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parent
MAP={k:[np.array(t).T for t in ts] for k,ts in json.loads((BASE/'data/map.json').read_text()).items()}
def sat(x,a,b):return max(a,min(b,x))
def inverse(mode,x,v):
    idx=sat(v/2-1,0,6)
    i=int(idx)
    m=MAP[mode]
    return float(np.interp(x,*m[i])*(1-idx+i)+(idx-i)*np.interp(x,*m[min(6,i+1)]))

class Actuator:
    def __init__(self):
        self.bias=0.
        self.prev=None
        self.past=0.
        self.delta=0.
    def pedal(self,v,a,gear,want,pitch,adaptive,emergency,hold):
        # The unmodified measured acceleration never enters a solver outside its support.
        if emergency or hold:
            self.prev=None
            self.bias=0.
            return -.95 if emergency else -.35
        if self.prev:
            g,cmd,ach=self.prev
            if gear!=g:self.bias=0.
            elif gear and abs(a-ach)<1.6 and abs(cmd-a)<2.0:
                self.bias=sat(.985*self.bias+.004*(cmd-a),-.075,.075)
        self.prev=gear,want,a
        # Estimate the zero-acceleration pedal by gear. A zero command has large engine braking.
        neutral=np.interp(v,[0,1,2,4,5,6,8,10,12,14,16],[.31,.35,.37,.39,.41,.43,.45,.47,.48,.49,.51])
        req=want+9.81*math.sin(math.radians(pitch))
        correction=self.bias if adaptive else 0.
        if gear==0:
            # Avoid adding engine torque in neutral during an upshift. Brake requests still pass.
            if req>=0:return .22
        if req<-4.2:
            return float(min(-.01,inverse('brake',req,v),-(abs(req)-4.2)/5))
        if gear==0 and v<.3:
            # Engine is uncoupled. No gear command is issued.
            return .64
        if req>0:
            u=inverse('gas',req,v)
            # Blend out poorly observed transient cells around a shift.
            quality=np.interp(v,[0,2,4,5,6,7,8,10,12,14],[0,.75,.9,0,0,.2,.7,.15,.9,.85])
            u=(neutral+req/13.2)*(1-quality)+u*quality
            u=neutral+(u-neutral)*min(1,req/1.25)
        else:
            u=neutral+req/(12 if gear==1 else 10)
        if gear>0 and req>0:
            # Torque slope identified around 2-4, 8 and 12-14 m/s. Avoid overdriving the next clutch.
            demand=neutral+req/float(np.interp(v,[0,2,4,6,8,10,12,14],[11,11.5,13,14,13,13,11,11]))
            uncertainty=min(1,abs(a-req)/4)
            u=(.5-.3*uncertainty)*u+(.5+.3*uncertainty)*demand
        return float(sat(u+correction,0,1))

def local_path(wps,pose):
    x,y,h=pose
    raw=np.asarray(wps)[:,:2]-[x,y]
    c,s=math.cos(h),math.sin(h)
    path=raw@np.array([[c,-s],[s,c]])
    path=path[np.r_[True,np.linalg.norm(np.diff(path,axis=0),axis=1)>.05]]
    if len(path)<2:raise ValueError('route exhausted')
    d=np.diff(path,axis=0)
    length=np.linalg.norm(d,axis=1)
    u=d/length[:,None]
    frac=np.clip(-np.sum(path[:-1]*u,axis=1),0,length)
    foot=path[:-1]+u*frac[:,None]
    k=np.argmin(np.sum(foot*foot,axis=1))
    arc=np.r_[0,np.cumsum(length)]
    arc-=arc[k]+frac[k]
    yaw=np.unwrap(np.arctan2(d[:,1],d[:,0]))
    mid=(arc[:-1]+arc[1:])/2
    return arc,path,yaw,mid,float(np.linalg.norm(foot[k]))

def track(path,x):
    arc,p,h,mid,_=path
    return np.interp(x,arc,p[:,1]),np.interp(x,mid,h)
def curve_target(path,v,target):
    arc,p,yaw,mid,_=path
    if len(mid)<2:return target
    curvature=np.abs(np.diff(yaw)/np.diff(mid))
    idx=(mid[:-1]>-3)&(mid[:-1]<max(22,v*3))
    if not idx.any():return target
    return min(target,float(np.min(np.sqrt(3.2/np.maximum(.001,curvature[idx])+6*np.maximum(0,mid[:-1][idx]-4)))))

class Lateral:
    def __init__(self):
        import casadi as ca
        self.solver=ca.external('steer',str(BASE/'profile/outputs/v2/compiled/steer.so')).map(23)
    def command(self,path,v,vy,r,d,ax,classic,offset=0.):
        # Invert the CARLA sign at the compiled model interface (left positive).
        look=sat(3.4+.62*v,4,13)
        y,h=track(path,look)
        pp=math.atan2(2*2.86*(y+offset),look**2+(y+offset)**2)
        if classic:
            steer=pp
        else:
            ts=.05*np.arange(1,25)
            speed=np.maximum(0,v+ax*ts)
            ref=np.cumsum(speed)*.05
            cy,ch=track(path,ref)
            z=np.tile(np.array([0,0,0,-vy,-r,-d])[:,None],(1,23))
            cand=np.linspace(-.47,.47,23)*min(1,30/max(1,v*v))+pp
            cand=np.clip(cand,-.54,.54)
            pred=np.asarray(self.solver(z,np.tile(speed[:,None],(1,23)),-cand[None,:])).reshape(6,23,24)
            cost=np.mean((pred[1]+cy+offset)**2+4*(pred[2]+ch)**2,axis=1)+.36*(cand-d)**2
            lateral=np.max(abs(pred[4]*speed),axis=1)
            cost[lateral>4]=np.inf
            if not np.isfinite(cost).any():raise ValueError('lateral')
            steer=cand[cost.argmin()]
        steer=sat(steer,d-.65*.05,d+.65*.05)
        steer=sat(steer,-min(.55,math.atan(3.2*2.86/max(.01,v*v))),min(.55,math.atan(3.2*2.86/max(.01,v*v))))
        return math.copysign(inverse("steer",abs(steer),v),steer),float(steer)

def idm(v,goal,gap,lead):
    a,b=3.,3.3
    s=2.+max(0.,v*1.15+v*(v-lead)/(2*math.sqrt(a*b)))
    return sat(a*(1-(v/max(goal,.01))**4-(s/max(.01,gap))**2),-6.5,3.5)

def tactical(v,goal,gap,lead,prev,limit):
    # 2 s shooting at 0.2 s with an independent lead-stop branch.
    t=.2*np.arange(1,11)
    cand=np.linspace(-6.5,3.5,41)
    acc=prev+np.clip(cand[:,None]-prev,-6*t,6*t)
    vel=np.maximum(0.,v+.2*np.cumsum(acc,axis=1))
    pos=np.cumsum(.1*(vel+np.column_stack([np.full(len(vel),v),vel[:,:-1]])),axis=1)
    error=(vel-goal)**2
    risk=np.maximum(0,pos+2+1.05*vel+vel**2/10-gap-lead**2/10)
    loss=np.mean(error+.11*acc**2+2*risk**2,axis=1)+.12*(cand-prev)**2
    loss[(cand>limit)|(cand< -6.5*limit/3.5)]=np.inf
    if not np.isfinite(loss).any():raise ValueError("force_budget")
    return float(cand[loss.argmin()])

