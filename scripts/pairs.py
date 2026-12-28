"""Paired signed differences. No cross-version joins or best-of-retry selection."""
from score import table,ROOT
from collections import defaultdict
from pathlib import Path
import numpy as np
import csv

KEY='version town idx seed length_m event target'.split()
MEASURES='finish progress avg peak sim_s still_pct restart_s contact_run contacts lanes red_line raw95 moving95 raw_peak sg95 sg_moving95 active_pct ax_min ax_max ay_peak bounds initial core95 band_pct rtf'.split()
def rows(name):
    with Path(name).open(newline='') as f:return list(csv.DictReader(f))
def match(records):
    groups=defaultdict(list)
    for r in records:
        if r.get('version') and r['version']!='unknown':
            group='first' if r['group'] in ('pilot1','pilot2','loo1') else r['group']
            groups[(group,)+tuple(r[key] for key in KEY)].append(r)
    for key,parts in groups.items():
        base=[r for r in parts if r['arm']=='full' and not r['off']]
        for r in parts:
            if r in base:continue
            m=r['off'] or r['arm']
            a=dict(zip(['campaign']+KEY,key))
            a.update(other=m,other_id=r['id'],direction='full-minus-other',base_id=base[0]['id'] if len(base)==1 else None)
            if len(base)!=1:a.update(status='unpaired')
            elif r.get('error') or base[0].get('error'):a.update(status='interrupted')
            elif r['valid']!='True' or base[0]['valid']!='True':a.update(status='event_invalid')
            else:
                a.update(status='paired')
                for k in MEASURES:
                    if r.get(k) and base[0].get(k):a['delta_'+k]=float(base[0][k])-float(r[k])
            yield a
def summary(pairs):
    groups=defaultdict(list)
    for p in pairs:
        if p['status']=='paired':
            for k in MEASURES:
                f='delta_'+k
                if f in p:groups[p['campaign'],p['other'],k].append(p[f])
    for (c,m,k),x in groups.items():
        a=np.array(x)
        yield dict(campaign=c,other=m,metric=k,n=len(x),mean=a.mean(),median=np.median(a),q25=np.percentile(a,25),
                   q75=np.percentile(a,75),lower=int((a<0).sum()),same=int((a==0).sum()),higher=int((a>0).sum()))
def main():
    pairs=list(match(rows(ROOT/'episodes.csv')))
    table('reports/ablations/paired.csv',pairs)
    table('reports/ablations/distribution.csv',list(summary(pairs)))
    print(len(pairs),'comparisons,',sum(r['status']=='paired' for r in pairs),'matched')
if __name__=='__main__':main()
