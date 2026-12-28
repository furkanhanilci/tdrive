"""Fit only role 0. Validate with held-out pedal offsets and swapped road positions."""
from pathlib import Path
import json,gzip,csv
import numpy as np
BASE=Path(__file__).resolve().parent
def load(mode,role):
    return np.asarray(json.load(gzip.open(BASE/f'records/bench/{mode}{role}.json.gz'))[1],float).transpose(1,0,2)
def observations(mode,role,v):
    obs=[]
    for series in load(mode,role):
        if mode=='steer':
            mask=(series[:,1]==v)&(series[:,0]%13>=8)&(abs(series[:,5]-v)<.5)
            a,b=abs(series[mask,8]),abs(series[mask,3])
        else:
            # Natural passages only. Keep gear changes, report their dispersion. No set_velocity data.
            mask=(abs(series[:,4]-v)<.65)&(series[:,0]<200)&((series[:,2]>0) if mode=='gas' else (series[:,2]<0))
            a,b=series[mask,6],series[mask,2]
        if len(a):obs.append((float(np.median(a)),float(np.median(b)),len(a),a,b))
    return obs
def calibrate():
    models={}
    result=[]
    for mode in ('gas','brake','steer'):
        model=[]
        for speed in range(2,15,2):
            train=observations(mode,0,speed)
            valid=observations(mode,1,speed)
            table=sorted([list(x[:2]) for x in train])
            assert train and valid,(mode,speed)
            if mode=='steer':table.insert(0,[0.,0.])
            model.append(table)
            a,b=np.array(table).T
            errors=np.hstack([np.abs(y-np.interp(x,a,b)) for _,_,_,x,y in valid])
            result.append([mode,speed,sum(x[2] for x in train),len(train),len(errors),*np.percentile(errors,[50,95,100]),a.min(),a.max()])
        models[mode]=model
    with (BASE/'tables/02_calibration.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow('map v_mps fit_n inputs test_n inverse_abs50 inverse_abs95 max_error min_input max_input'.split())
        w.writerows(result)
    (BASE/'data/map.json').write_text(json.dumps(models,indent=1))
if __name__=='__main__':calibrate()
