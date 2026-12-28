"""Paired inference, authority accounting and data lineage. Read only inputs."""
from pathlib import Path
from itertools import product
import json, csv, hashlib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image
D=Path('scripts/audit_astra')
F=Path('outputs/figures/audit_astra')

def paired(rows):
    data=pd.DataFrame([dict(token=r['token'],arm=r['variant'],score=100*r['N8_tauDRIVE_Hetero_RiskSelect']['score']) for r in rows])
    p=data.pivot(index='token',columns='arm',values='score')
    assert len(p)>1 and np.isfinite(p.values).all()
    x=p.three_views-p.repeat_front
    p['delta']=x
    p['leave_out']=(x.sum()-x)/(len(x)-1)
    draws=np.asarray(list(product([-1,1],repeat=len(x))))@x.values
    return p,(np.abs(draws)>=abs(x.sum())-1e-10).mean()

def authority(a):
    assert a.frame.is_unique and (np.diff(a.sim_ns)==50000000).all()
    dt=(a.command_ns-a.capture_ns)/1e6
    assert (dt>=0).all()
    reject=~a.m15_accepted
    primary=a.m22_source.eq('primary_acados')
    return dict(n=len(a),rejected=int(reject.sum()),brake_only=int((reject & a.brake.eq(.5)&a.steer.eq(0)&a.throttle.eq(0)).sum()),primary=int(primary.sum()),late_primary=int((primary & (dt>50)).sum()),over50=int((dt>50).sum()),p95=dt.quantile(.95))

def run():
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained',sharex=True)
    for ax,v in zip(axes,['1.1','2.1.2']):
        p,prob=paired(json.loads((D/f'navsim_v{v}.json').read_text()))
        print(v,p.mean().to_dict(),'p',prob,'LOO',p.leave_out.min(),p.leave_out.max())
        p.to_csv(F/f'paired_{v}.csv')
        ax.barh(p.index.str[:8],p.delta,color='#0072B2')
        ax.axvline(0,color='black',lw=.7)
        ax.set(title=f'NAVSIM {v} · exact p = {prob:.3f}',xlabel='N8 change (points)')
    fig.suptitle('Three views vs repeated front · validation only')
    fig.savefig(F/'paired.png',dpi=300)
    with Image.open(F/'paired.png') as im:assert min(im.info['dpi'])>=299.9
    for k in ['C13a','C13b','C4']:
        print(k,authority(pd.read_csv(F/(k+'.csv'))))
    p=pd.read_csv(F/'perturb.csv').pivot(index='i',columns='variant',values='m15_accepted').astype(int)
    print('interaction M15', (p.clean-p.noA-p.noB+p.noAB).mean())
    a=pd.read_csv(F/'atlas_carla.csv')
    x=a[(a.id=='C8') & a.matched]
    print('C8',x.failure.value_counts().to_dict(),x.m14_ok_rate.mean(),x.m22_wrong_accept.sum(),x.urban.sum())
    print('urban full',sum(x.urban & x.route_completion_pct.ge(100)))
    print('C4',a[a.id=='C4'].mean_speed_mps.mean())
    changes=[]
    for r in csv.DictReader(open(D/'inventory.csv')):
        if not r['sha256']:continue
        f=Path(r['path'])
        if hashlib.sha256(f.read_bytes()).hexdigest()!=r['sha256']:changes.append(str(f))
    assert sorted(changes)==sorted(l[6:] for l in (D/'production.patch').read_text().splitlines() if l.startswith('+++ b/'))
    print('changed',len(changes))
    rows=[]
    for folder in ['rebuilt','core']:
        for f in sorted((F/folder).glob('*.csv')):
            old=Path('outputs','tables' if f.name.startswith('T') else 'figures',f.name)
            if not old.exists():continue
            with old.open() as h:before=list(csv.reader(h))
            with f.open() as h:after=list(csv.reader(h))
            for i,(a,b) in enumerate(__import__('itertools').zip_longest(before,after,fillvalue=[])):
                for j,(u,v) in enumerate(__import__('itertools').zip_longest(a,b)):
                    rows.append((old,i+1,j+1,u,v,u==v))
    q=pd.DataFrame(rows,columns=['source','row','column','original','rebuilt','exact'])
    q.to_csv(D/'cells.csv',index=False)
    print('positional',q.source.nunique(),len(q),q.exact.sum())
    print(q[~q.exact].groupby('source').size().to_string())
if __name__=='__main__':run()
