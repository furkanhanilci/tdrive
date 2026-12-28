"""Recompute the simulation audit from raw frame logs. No test set access."""
from pathlib import Path
import collections,json,csv
import numpy as np
D=Path('outputs/v2')
groups=['speed25','rain10','fused2','only_rgb','rgbfast','rgbtrack','rgbfinal','six_rgb','dual_live','headlessrain','extendedrain','live_final','live_hold','validation_rgb','extra_rgb','traced_rgb','filtered_rgb']
stats={}
details=[]
for g in groups:
    files=sorted((D/g).glob('*_v2.json'))
    if not files:continue
    pairs=[json.loads(f.read_text()) for f in files]
    rows=[]
    for e,r in pairs:
        assert e['m17_ok'] and not e['m22_wrong_accept'] and len(r)==e['steps_executed']
        for x in r:
            if x['command_origin']=='m15':
                assert x['m13_accepted'] and x['v2']['joint'] and x['v2']['rho']<=1 and x['m22_source']=='primary_v2'
                assert x['capture_ns']<=x['authority_ns']<=x['write_ns']<=x['command_ns']
                assert not (x['throttle'] and x['brake'])
            if 'rgb' in x:
                z=x['rgb']
                if not z['fresh']:assert z['cap']==0 and x['throttle']==0
                if z['fresh']:assert 0<=x['observation_frame']-z['frame']<=6
                if 'target' in x['v2']:assert x['v2']['target']<=z['cap']+1e-6
        def lowered(x):
            z=x.get('rgb',{})
            return bool(z.get('fresh') and z['cap']<x['v2'].get('goal',0.) and x['command_origin']=='m15')
        details.append(dict(group=g,id=e['run_id'],town=e['town'],weather=e['weather'],n=len(r),
            goal=e['goal_within_5m'],end_mps=round(r[-1]['speed_mps'],3),progress=e['route_completion_pct'],
            contacts=e['collisions'],lanes=e['lane_invasions'],limited=sum(map(lowered,r)),
            stale=sum(not x.get('rgb',{'fresh':True})['fresh'] for x in r),
            wall95=round(float(np.percentile([x['wall_ms'] for x in r],95)),3)))
        rows.extend(r)
    def pct(key,a=95):return round(float(np.percentile(a=key,q=a)),3)
    out=dict(n=len(rows),episodes=len(pairs),goals=sum(e['goal_within_5m'] for e,r in pairs),
        progress=round(float(np.mean([e['route_completion_pct'] for e,r in pairs])),3),
        contacts=sum(e['collisions'] for e,r in pairs),lanes=sum(e['lane_invasions'] for e,r in pairs),
        wall=pct([x['wall_ms'] for x in rows]),late=sum(x['wall_ms']>50 for x in rows),
        jerk=pct([abs(x['jerk_mps3']) for x in rows if x['jerk_mps3']!=None]),
        max_kmh=round(3.6*max(x['speed_mps'] for x in rows),2))
    if 'rgb' in rows[0]:
        out['cycle']=pct([x['cycle_ms'] for x in rows])
        out['rear_batches']=len({x['rgb']['surround']['frame'] for x in rows if x['rgb'].get('surround')})
    reviews=[json.loads(p.read_text()) for p in (D/g).glob('*/*.vqa')]
    if reviews:
        assert all(not a['authority'] for a in reviews)
        out.update(labels=dict(collections.Counter(a['label'] for a in reviews)),review=sum(a['review'] for a in reviews),
                   inference50=pct([a['ms'] for a in reviews],50),age50=pct([a['age_ms'] for a in reviews],50))
    stats[g]=out
    print(g,out)
(D/'vision/metrics.json').write_text(json.dumps(stats,indent=2))
with open(D/'vision/routes.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=details[0].keys())
    w.writeheader()
    w.writerows(details)
