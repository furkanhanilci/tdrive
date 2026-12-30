"""Route-level finite-population difference estimator. JSONL, one row per frame of sampling (route)."""
import argparse
import json
from pathlib import Path
import numpy as np

SEEN={'Town03','Town04','Town05','Town10HD_Opt'}
HELD={'Town01','Town02','Town06','Town07'}


def estimate(rows,beta=1.,draws=10000):
    """y and proxy are already paired treatment-minus-baseline contrasts.
    Unobserved closed outcomes MUST be null. beta is fixed before evaluation.
    """
    if not rows or len({r['id'] for r in rows})!=len(rows):
        raise ValueError('empty or duplicate')
    n=len(rows)
    x=np.array([r['proxy'] for r in rows],float)
    p=np.array([r['pi'] for r in rows],float)
    use=np.array([r['y'] is not None for r in rows])
    y=np.array([r['y'] if u else 0 for r,u in zip(rows,use)],float)
    if (not np.isfinite([x,p,y]).all() or not np.isfinite(beta) or
            min(p)<=0 or max(p)>1 or not use.any() or ((p==1)&~use).any()):
        raise ValueError('support, completeness or numerical failure')
    w=use/p
    z=w*y
    diff=z+beta*x*(1-w)
    blocks={}
    for i,r in enumerate(rows):
        if not r['section'] or r['town'] not in SEEN|HELD:
            raise ValueError('section or town')
        blocks.setdefault(r['town'],{}).setdefault(r['section'],[]).append(i)
    # Paired route contributions stay together within each shared-road component.
    rng=np.random.default_rng(307)
    totals=np.zeros((draws,3))
    for town in sorted(blocks):
        g=blocks[town]
        b=np.array([[len(g[k]),z[g[k]].sum(),diff[g[k]].sum()] for k in sorted(g)])
        totals+=b[rng.integers(len(b),size=(draws,len(b)))].sum(axis=1)
    interval=np.quantile(totals[:,1:]/totals[:,0,None],[.025,.975],axis=0).T.tolist()
    ok=all(len(g)>1 for g in blocks.values())
    return dict(N=n,n=int(use.sum()),raw=float(y[use].mean()),ht=float(z.mean()),
                hajek=float(z.sum()/w.sum()),adjusted=float(diff.mean()),
                n_eff=float(w.sum()**2/(w@w)),beta=beta,draws=draws,
                clusters=sum(map(len,blocks.values())),ci_ht=interval[0] if ok else None,
                ci_adjusted=interval[1] if ok else None,
                mae_proxy=float(np.mean(abs(y[use]-x[use]))),
                sign_agreement=float(np.mean(np.sign(x[use])==np.sign(y[use]))))


def comfort(v,comfortable):
    v=np.asarray(v,float)
    c=np.asarray(comfortable)
    if v.ndim!=1 or not v.size or c.shape!=v.shape or c.dtype!=bool or not np.isfinite(v).all():
        raise ValueError('invalid comfort observations')
    moving=v>.5
    return dict(idle_fraction=float((v<.1).mean()),active_n=int(moving.sum()),
                active_only=float(c[moving].mean()) if moving.any() else None,
                active_lower_bound=float((moving & c).mean()))


def split(rows,beta):
    if len({r['id'] for r in rows})!=1920:
        raise ValueError('not a full sampling frame')
    results={}
    for key,towns in [('seen',SEEN),('held',HELD)]:
        sub=sorted((r for r in rows if r['town'] in towns),key=lambda r:r['id'])
        if len(sub)!=960:
            raise ValueError('split')
        results[key]=estimate(sub,beta)
    return results


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('paired',type=Path)
    p.add_argument('--beta',type=float,required=True)
    args=p.parse_args()
    print(json.dumps(split([json.loads(line) for line in args.paired.read_text().splitlines()],
                           args.beta),allow_nan=False,indent=2))
