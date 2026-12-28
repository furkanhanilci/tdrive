"""Compare like-for-like runs and check raw authority/timing evidence."""
import json
from pathlib import Path
import numpy as np
D=Path("outputs/v2")

def read(group):
    return {p.stem:json.loads(p.read_text()) for p in (D/group).glob('*_v2.json')}

def camera(group):
    ep,rows=read(group)['clear_1_v2']
    preds=[json.loads(x) for x in (D/group/'predictions.jsonl').read_text().splitlines()]
    submitted={r['cameras']['submitted'] for r in rows}-{None}
    assert preds and all(p['frame'] in submitted and not p['authority'] and
        p['stale']==(p['age_ms']>500) and np.isfinite(p['pred']).all() for p in preds)
    assert all(x['frame']<y['frame'] for x,y in zip(preds,preds[1:]))
    return dict(proposals=len(preds),stale=sum(p['stale'] for p in preds),
                age_ms=np.percentile([p['age_ms'] for p in preds],[0,50,95]).tolist(),
                cycle_ms=np.percentile([r['cycle_ms'] for r in rows],[50,95,100]).tolist(),
                submitted=len(submitted),unique_frames=[len({r['cameras']['latest'][i] for r in rows}-{ -1 }) for i in range(6)])

def paired(a,b,n):
    left,right=read(a),read(b)
    assert left.keys()==right.keys() and len(left)==n
    pairs={}
    for k,(ep,rows) in left.items():
        e,r=right[k]
        for field in ('route_id','town','scenario','weather'):
            assert e[field]==ep[field]
        assert e['first_gear_launch'] and e['m17_ok'] and not e['m22_wrong_accept']
        if e['scenario']=='low_grip':
            np.testing.assert_allclose(r[0]['wheel_friction'],[1.1]*4,atol=1e-5)
        pairs[k]=[dict(goal=x['goal_within_5m'],progress=x['route_completion_pct'],
            lane=x['lane_invasions'],collisions=x['collisions'],frames=len(y),
            jerk95=float(np.percentile([abs(z['jerk_mps3']) for z in y[1:]],95)),
            non_primary=sum(z['command_origin']!='m15' for z in y)) for x,y in ((ep,rows),(e,r))]
    return pairs

def angle(group):
    rows=read(group)['clear_26_v2'][1]
    vals=[abs(x['v2']['delta']-y['angle']) for x,y in zip(rows,rows[1:]) if x['command_origin']=='m15' and abs(x['angle'])>.25]
    return [len(vals),float(np.mean(vals))]

def launch(src):
    a=np.array(json.loads((D/src).read_text()))
    peaks=[max(a[(a[:,0]==s)&(a[:,2]==j),5]) for s in [0,7,14,21] for j in range(24)]
    return [float(np.median(peaks)),int(np.sum(np.array(peaks)>3.5))]

resume=read('resume6')
assert len(resume)==2
recovery={}
for key,(e,r) in resume.items():
    assert len(r)==640 and e['m17_ok'] and not e['collisions'] and not e['lane_invasions']
    assert r[340]['speed_mps']<.1 and r[340]['v2']['behavior']=='HOLD'
    recovery[key]=next((x['frame']-340)*.05 for x in r[340:] if x['speed_mps']>1.)
report=dict(recovery_seconds=recovery,hold=paired('isolated_stress','preview6_stress',6),clear=paired('isolated','preview5',8),stress=paired('isolated_stress','preview5_stress',6),
            lock={g:angle(g) for g in ('preview4','preview5','repeat5')},
            launch={f:launch(f) for f in ('launch_eval.json','launch_first.json')},
            cameras={g:camera(g) for g in ('shadow1','shadow5')})
(D/'revision/audit.json').write_text(json.dumps(report,indent=2))
print(report['cameras'])
