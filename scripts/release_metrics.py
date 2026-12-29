"""Assign physical differences at t+1 to command t. No smoothing over regime boundaries for raw metrics."""
from pathlib import Path
import csv,sys
import numpy as np
from scipy.signal import savgol_filter

def metrics(data):
    brk=data['brk'][:-1].astype(bool)
    j=np.diff(data['a'])/.05
    sg=savgol_filter(data['a'],5,2,deriv=1,delta=.05)[1:]
    moving=data['v'][1:]>.5
    release=np.zeros(len(brk),bool)
    for i in np.flatnonzero(brk[:-1]&~brk[1:])+1:release[i:i+20]=True
    release &= ~brk
    def stats(x,p=95):
        return round(float(np.percentile(abs(x),p)),4) if len(x) else None
    for name,mask in [('all',np.ones(len(j),bool)),('nominal',~(brk|release)),('BRK',brk),('release',release)]:
        if not mask.any():continue
        yield [name,int(mask.sum()),stats(j[mask]),stats(j[mask&moving]),stats(j[mask],100),stats(sg[mask&moving]),
               round(float(data['v'][1:][mask].min()),4),round(float(.05*data['v'][1:][mask].sum()),4),
               int(((data['a'][1:][mask]<-6.5)|(data['a'][1:][mask]>3.5)).sum())]

if __name__=='__main__':
    w=csv.writer(sys.stdout)
    w.writerow('experiment,regime,n,p95,moving_p95,peak,sg_moving_p95,min_v,travel_m,ax_out'.split(','))
    for f in sorted(sys.argv[1:]):
        d=np.genfromtxt(f,names=True,delimiter=',')
        assert np.all(np.diff(d['frame'])==1) and np.all(d['gas']*d['brake']==0)
        assert np.all(d['brake'][d['brk']==1]==.95)
        for row in metrics(d):w.writerow([Path(f).stem,*row])
