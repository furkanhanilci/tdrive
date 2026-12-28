"""Descriptive development only. One equal-weight observation per log."""
from devdata import *
from experiments import e2_score_navsim_hetero_dual as m
import numpy as np,csv
from collections import defaultdict
seeded=defaultdict(list)
for fn in (D/'gtrs').glob('*.json'):
 g=json.loads(fn.read_text())
 if g['log'] in blocked:raise ValueError('final')
 name=fn.name
 files=[D/'pool'/(p+'_'+name) for p in ('planner-rl','ddim5','ddim2')]
 traj=[json.loads(f.read_text()) for f in files]
 assert all(t['images']==g['images'] and t['seed']==g['seed'] for t in traj)
 for suite in (D/'scores').iterdir():
    paths=[suite/f.name for f in files]
    if not all(f.exists() for f in paths):continue
    scored=[json.loads(p.read_text()) for p in paths]
    assert all(sha(f.read_bytes())==v['digest'] for f,v in zip(files,scored))
    xy=np.array(traj[0]['pred']+traj[1]['pred'])
    speed=scored[0]['speed']
    n8=m._select_candidate(xy,speed,True)
    idx=int(np.argmax(g['scores']))
    assert 0<=idx<12 and idx==g['selected']
    a,b,c=[np.array([p[0] for p in z['scores']])*100 for z in scored]
    y=np.r_[a,b]
    seeded[(suite.name,g['log'],g['role'],speed)].append([y[n8],y[idx],y.max(),a.max(),b.max(),max(a.max(),c.max()),float(idx>=6),g['ms'],traj[0]['ms']])
meta=['suite','log','role','speed']
cols=['N8','GTRS','oracle','flow_max','ddim5_max','ddim2_pool_max','diff_share','GTRS_ms','Qwen_ms']
with (D/'nav.csv').open('w') as f:
 writer=csv.writer(f)
 writer.writerow(meta+cols)
 rows=[]
 for key,z in sorted(seeded.items()):
    if len(z)!=3:continue
    row=[*key,*np.mean(z,axis=0)]
    writer.writerow(row)
    rows.append(dict(zip(meta+cols,row)))
for suite in sorted({r['suite'] for r in rows}):
 rr=[r for r in rows if r['suite']==suite]
 for k,sub in [('all',rr),('moving',[r for r in rr if r['speed']>=.1]),('stopped',[r for r in rr if r['speed']<.1]),('validation',[r for r in rr if r['role']=='validation'])]:
    if not sub:continue
    delta=np.array([r['GTRS']-r['N8'] for r in sub])
    ci=np.percentile(np.random.default_rng(42).choice(delta,(5000,len(delta))).mean(1),[2.5,97.5])
    print(suite,k,len(sub),np.mean([[r[c] for c in cols] for r in sub],axis=0).round(3),ci.round(3))
