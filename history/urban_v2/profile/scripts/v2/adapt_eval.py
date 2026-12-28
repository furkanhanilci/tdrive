"""Causal steering and yaw observer evaluation using stored input sequences."""
import json
import numpy as np
from pathlib import Path
from taudrive.v2.observer import Observer
D=Path('outputs/v2')
def evaluate(path,rate):
    r=np.array(json.loads(path.read_text())[1])
    # command sent at i, angle feedback at i+1
    estimator=Observer(rate)
    errors=[]
    for i in range(140,len(r)-1):
        _,v,vy,yaw,dl,dr,u=r[i,:7]
        est=estimator.update(v,yaw,.5*(dl+dr),u)
        truth=np.mean(r[i+1,4:6])
        if abs(u)>.015:
            errors.append([est['raw']-truth,est['adapted']-truth,est['yaw_raw']-r[i+1,3],est['yaw_est']-r[i+1,3]])
    return np.sqrt(np.mean(np.square(errors),axis=0))
def split(role,rate):
    return {p.stem:evaluate(p,rate).tolist() for p in sorted((D/'identification').glob(role+'*.json'))}
grid={}
for rate in (.03,.06,.12,.24,.4,.6):
    vals=split('fit',rate)
    grid[rate]=np.mean(list(vals.values()),0).tolist()
rate=min(grid,key=lambda a:grid[a][1]+grid[a][3])
results=split('check',rate)
print(rate,np.mean(list(results.values()),axis=0),len(results))
(D/'vision/observer.json').write_text(json.dumps(dict(grid=grid,rate=rate,check=results),indent=2))
metrics=[]
for p in sorted((D/'preview5').glob('*.json')):
    r=json.loads(p.read_text())[1]
    est=Observer(rate)
    for x,y in zip(r,r[1:]):
        pred=est.update(x['speed_mps'],0,x['angle'],-x['steer'])
        if x['command_origin']=='m15' and .015<abs(x['steer'])<.15:
            metrics.append([abs(h-y['angle']) for h in (x['v2']['delta'],pred['raw'],pred['adapted'])])
print('observed steering MAE (calibrated,linear,adaptive)',len(metrics),np.mean(metrics,0))
