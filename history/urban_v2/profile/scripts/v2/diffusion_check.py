"""Repeat DDIM on three unlocked train scenes in an isolated result folder."""
import itertools,json,numpy as np
import diffusion as dd
source = dd.D
dest = source/'diffusion_repeat'
(dest/'pool').mkdir(parents=True,exist_ok=True)
scenes = dd.scenes
dd.scenes = lambda: itertools.islice((x for x in scenes() if x[2]['role']=='train'),3)
dd.D = dest
dd.main()
results={}
for path in sorted((dest/'pool').glob('ddim*.json')):
    old,new=[json.loads(p.read_text()) for p in (source/'pool'/path.name,path)]
    assert all(old[k]==new[k] for k in ('token','seed','images','planner'))
    a,b=[np.array(z['pred']) for z in (old,new)]
    assert b.shape==(6,8,3) and np.isfinite(b).all()
    results[path.name]=dict(max_abs=float(np.max(abs(a-b))),ms=new['ms'])
assert len(results)==18
(dest/'parity.json').write_text(json.dumps(results,indent=2))
print('max',max(x['max_abs'] for x in results.values()))
