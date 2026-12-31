"""Lateral component benchmark conditional on measured forward speed and steering commands."""
from pathlib import Path
import json,numpy as np
from types import SimpleNamespace
from upstream_v2.garage_kinematic_bicycle_model import KinematicBicycleModel
from taudrive.v2.control import lateral_model
root=Path('outputs/v2')
runs={f.stem:np.array(json.loads(f.read_text())[1]) for f in (root/'identification').glob('*.json')}
assert len(runs)==24
fit=np.concatenate([r[145:215] for name,r in runs.items() if name.startswith('fit')])
# Conversion and bicycle gain fitted separately by speed region.
knot=[2.,5.,8.,11.]
gains=[]
for k in knot:
    r=fit[(abs(fit[:,1]-k)<1.4)&(abs(fit[:,6])>.03)]
    gains.append(np.median((r[:,4]+r[:,5])/(2*r[:,6])))
garage=KinematicBicycleModel(SimpleNamespace(time_step=.05,front_wheel_base=-.090769015,rear_wheel_base=1.4178275,steering_gain=.36848336,brake_acceleration=-4.952399,throttle_acceleration=.5633837,throttle_values=None,brake_values=None,throttle_threshold_during_forecasting=.3))
models=['garage','kinematic','pacejka','implicit']
out={'gain':gains,'runs':{}}
L=2.86
lf=L*.45
lr=L-lf
def dynamics(name,z,v,u):
    y,r=z
    d=u*np.interp(v,knot,gains)
    if name=='garage':
        xy,h,_=garage.forecast_other_vehicles(np.zeros((1,3)),np.zeros(1),np.array([v]),np.array([[u,0.,0.]]))
        return xy[0,1]/.05,h[0]/.05
    if name=='kinematic':
        return lr*v*np.tan(d)/L,v*np.tan(d)/L
    if name=='implicit':
        # Backward Euler linear tire system solved as a coupled 2x2 problem.
        cf,cr=70000,75000
        m,I=1696,2700
        s=max(.01,v)
        b=(cr*lr-cf*lf)/s
        mat=np.array([[m/.05+(cf+cr)/s,m*v-b],[-b,I/.05+(lf**2*cf+lr**2*cr)/s]])
        return np.linalg.solve(mat,[m*y/.05+cf*d,I*r/.05+lf*cf*d])
    for i in range(5):
        def tire(a,load):
            b=8*a
            return .85*load*np.sin(1.32*np.arctan(b-.8*(b-np.arctan(b))))
        f=tire(d-np.arctan((y+lf*r)/max(3,v)),1696*9.81*lr/L)*np.cos(d)
        b=tire(np.arctan((lr*r-y)/max(3,v)),1696*9.81*lf/L)
        w=np.clip((v-3)/3,0,1)
        rk=v*np.tan(d)/L
        y,r=y+.01*(w*((b+f)/1696-v*r)+(1-w)*(lr*rk-y)/.12),r+.01*(w*(lf*f-lr*b)/2700+(1-w)*(rk-r)/.12)
    return y,r
for key,rows in sorted(runs.items()):
    errors={}
    for model in models:
        err=[]
        for i in range(140,220,5):
            z=rows[i,2:4]
            theta=rows[i,11]
            xy=rows[i,9:11].copy()
            for j in range(i,i+20):
                v=max(0,rows[j,1])
                z=dynamics(model,z,v,rows[j,6])
                c,s=np.cos(theta),np.sin(theta)
                xy+=.05*np.array([v*c-z[0]*s,v*s+z[0]*c])
                theta+=.05*z[1]
                if j-i in (1,9,19):err.append([*(z-rows[j+1,2:4]),np.linalg.norm(xy-rows[j+1,9:11])])
        errors[model]=np.sqrt(np.mean(np.array(err).reshape(-1,3,3)**2,0)).tolist()
    out['runs'][key]=errors
for subset in ['fit','check']:
 for model in models:
    rms=np.mean([e[model] for k,e in out['runs'].items() if k.startswith(subset)],0)
    print(subset,model,rms[-1].round(4))
print(gains)
(root/'vehicle.json').write_text(json.dumps(out))
