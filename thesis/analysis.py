"""Paired analysis of the main drives. Unit: route. Seeds of one route are averaged first.

usage: analysis.py RESULTS OUT.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

DRAWS = 10000


def pair(a, b):
    if set(a) != set(b) or not a:
        raise ValueError(('routes differ', sorted(set(a) ^ set(b))))
    return np.array([float(a[k])-float(b[k]) for k in sorted(a)])


def compare(a, b):
    """Mean difference a-b, bootstrap interval over routes, sign-flip p value."""
    d = pair(a, b)
    rng = np.random.default_rng(307)
    means = d[rng.integers(0, len(d), (DRAWS, len(d)))].mean(1)
    flips = (d*rng.choice([-1., 1.], (DRAWS, len(d)))).mean(1)
    return dict(n=len(d), mean=float(d.mean()), median=float(np.median(d)), low=float(np.percentile(means, 2.5)),
                high=float(np.percentile(means, 97.5)), p=float((1+(np.abs(flips) >= abs(d.mean())-1e-12).sum())/(1+DRAWS)))


def mcnemar(a, b):
    d = pair(a, b)
    up, down = int((d > 0).sum()), int((d < 0).sum())
    n = up+down
    return min(1., 2*sum(math.comb(n, i) for i in range(min(up, down)+1))*.5**n) if n else 1.


def holm(p):
    out, high = {}, 0.
    for i, k in enumerate(sorted(p, key=p.get)):
        high = max(high, min(1., (len(p)-i)*p[k]))
        out[k] = high
    return out


def table(root):
    from main_score import judge
    return {d.name: {f.name: judge(f) for f in sorted(d.iterdir()) if (f/'end.json').exists() and '.fault' not in f.name}
            for d in sorted(Path(root).iterdir()) if d.is_dir()}


def over_seeds(t, arm, key, seeds=(307, 431, 719)):
    rows = [t[f'{arm}-{s}'] for s in seeds]
    common = set.intersection(*map(set, rows))
    return {k: float(np.mean([r[k][key] for r in rows])) for k in common}


def questions(t):
    one = lambda name, key: {k: v[key] for k, v in t[name].items()}
    q = dict(Q1=dict(compare(one('V2-307', 'success'), one('V1-307', 'success')), p=mcnemar(one('V2-307', 'success'), one('V1-307', 'success'))),
             Q2=compare(one('S0-307', 'rc'), one('V2-307', 'rc')))
    if 'E3-307' in t:
        small = {k for k in t['E3-307']}
        q['Q3'] = compare(over_seeds(t, 'E3', 'ds'), {k: v for k, v in over_seeds(t, 'V3', 'ds').items() if k in small})
    for k, v in holm({k: v['p'] for k, v in q.items()}).items():
        q[k]['p_holm'] = v
    q['V3-RB'] = compare(one('V3-307', 'ds'), one('RB', 'ds'))
    return q


if __name__ == '__main__':
    t = table(sys.argv[1])
    q = questions(t)
    Path(sys.argv[2]).write_text(json.dumps(dict(rows=t, questions=q), indent=1))
    for n, r in t.items():
        v = list(r.values())
        print(n, len(v), ' '.join(f'{k}={np.mean([x[k] for x in v]):.2f}' for k in ('ds', 'rc', 'success', 'red', 'off_lane', 'mean_kmh', 'mrc', 'brk')))
    print(json.dumps(q, indent=1))
