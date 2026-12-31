"""Freeze per-scene choices before evaluation, using only the observed speed and proposals."""
from devdata import D,scenes
from experiments.e2_score_navsim_hetero_dual import _select_candidate
import json,math
from collections import Counter
import numpy as np

records=[]
for lg,frames,meta in scenes():
    token=meta['token']
    speed=math.hypot(*frames[-1]['ego_dynamic_state'][:2])
    assert math.isfinite(speed)
    for seed in (42,43,44):
        key=f'{seed}_{token}.json'
        a,b=[json.loads((D/'pool'/f'{planner}_{key}').read_text()) for planner in ('planner-rl','ddim5')]
        g=json.loads((D/'gtrs'/key).read_text())
        assert all(x['images']==meta['images'] and x['token']==token and x['seed']==seed and x['log']==lg for x in (a,b,g))
        xy=np.asarray(a['pred']+b['pred'])
        assert xy.shape==(12,8,3) and np.isfinite(xy).all()
        assert len(g['scores'])==12 and np.isfinite(g['scores']).all()
        index=int(np.argmax(g['scores'])) if speed>=.1 else _select_candidate(xy,speed,True)
        records.append(dict(token=token,seed=seed,speed=speed,selector='gtrs' if speed>=.1 else 'n8',
                            index=index,source='flow' if index<6 else 'diffusion',proposal=xy[index].tolist(),authority=False))
assert len(records)==150
(D/'vision/expert_choices.json').write_text(json.dumps(records,allow_nan=False))
print(Counter((r['selector'],r['source']) for r in records))
