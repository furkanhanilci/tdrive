"""Tables and tests of the locked drives of the ready model, see ON_KAYIT.md.

usage: ready_analysis.py RESULTS OUT.json      before all drives are there it only prints means, no tests
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

from analysis import compare, holm, mcnemar
from main_score import COST

NEED, NEAR, WIDE = 30, 30., 3.5
RED = re.compile(r'\bred\b.*\blight|\blight.*\bred\b')
CAR = re.compile(r'\b(car|vehicle|van|truck|suv|ambulance|firetruck|motorcycle|police)\b')


def public(r):
    """Score and success with the lane rule of the public leaderboard. rc, contacts and red come from main_score."""
    fine = math.prod(COST[k]**n for k, n in r['contacts'].items())*COST['red']**r['red']*(1-min(1., r['wrong']))
    return dict(success=bool(r['rc'] >= 100. and not r['contacts'] and not r['red'] and r['wrong'] < .01), ds=r['rc']*fine)


def truth(said, r):
    """What one sentence claims, checked against the referee row of the same step. Says nothing where nothing can be checked."""
    out, text = {}, said.lower()
    red = bool(RED.search(text))
    if r['light'] == 'Red':
        out['red_seen'] = red
    elif red and r['light'] == 'Green':
        out['red_invented'] = True
    if CAR.search(text):
        c, s = math.cos(r['yaw']), math.sin(r['yaw'])
        ahead = [((a[2]-r['x'])*c+(a[3]-r['y'])*s, -(a[2]-r['x'])*s+(a[3]-r['y'])*c) for a in r['actors'] if a[1] == 'vehicle']
        out['car_true'] = any(0 < f < NEAR and abs(q) < WIDE for f, q in ahead)
    return out


def count(checks):
    out = {}
    for k in sorted({k for c in checks for k in c}):
        v = [c[k] for c in checks if k in c]
        out[k] = dict(n=len(v), share=float(np.mean(v)))
    return out


def sentences(folder):
    rows, last, out = {r['frame']: r for r in map(json.loads, (folder/'referee.jsonl').open())}, None, []
    for t in map(json.loads, (folder/'ticks.jsonl').open()):
        said = (t['said'] or [''])[0]
        r = rows.get(t['decision']['frame'])
        if r and said and said != last:            # a sentence that stays the same is one claim, not many
            out.append(truth(said, r))
            last = said
    return out


def questions(t):
    one = lambda arm, key: {k: public(v)[key] if key in ('success', 'ds') else v[key] for k, v in t[arm].items()}
    for a in ('N0', 'N1', 'P0'):
        if len(t.get(a, {})) != NEED:
            raise ValueError(('not complete', a, len(t.get(a, {}))))
    q = dict(Q1=dict(compare(one('N1', 'success'), one('N0', 'success')), p=mcnemar(one('N1', 'success'), one('N0', 'success'))),
             Q2=compare(one('P0', 'rc'), one('N0', 'rc')))
    # The third question has its own lock. Until it is answered it counts as p = 1, which never helps the other two.
    for k, v in holm(dict({k: v['p'] for k, v in q.items()}, Q3=1.)).items():
        if k in q:
            q[k]['p_holm'] = v
    for a, b in (('N1', 'N0'), ('K0', 'N0'), ('K1', 'K0'), ('P0', 'N0')):
        if len(t.get(a, {})) == len(t.get(b, {})) == NEED:
            q[f'{a}-{b}'] = compare(one(a, 'ds'), one(b, 'ds'))
    return q


def table(root):
    import lanes
    from main_score import judge
    out = {}
    for arm in sorted(p for p in Path(root).iterdir() if p.is_dir() and not p.name.startswith('card')):
        for f in sorted(arm.iterdir()):
            if (f/'end.json').exists() and '.fault' not in f.name:
                spec = json.loads((f/'spec.json').read_text())
                out.setdefault(arm.name, {})[f.name] = dict(judge(f), **lanes.read(f), town=spec['town'])
    return out


if __name__ == '__main__':
    t, root = table(sys.argv[1]), Path(sys.argv[1])
    for a, rows in t.items():
        v = [dict(r, **{'strict_success': r['success'], 'strict_ds': r['ds']}, **public(r)) for r in rows.values()]
        print(a, len(v), ' '.join(f'{k}={np.mean([x[k] for x in v]):.2f}' for k in ('ds', 'success', 'rc', 'red', 'wrong', 'beside', 'strict_success', 'mean_kmh')),
              'contacts', sum(sum(x['contacts'].values()) for x in v), 'why', {w: sum(x['why'] == w for x in v) for w in sorted({x['why'] for x in v})})
        said = [c for f in rows for c in sentences(root/a/f)]
        if said:
            print('   sentences', count(said))
    try:
        q = questions(t)
        print(json.dumps(q, indent=1))
    except ValueError as exc:
        q = None
        print('no tests yet', exc)
    Path(sys.argv[2]).write_text(json.dumps(dict(rows=t, questions=q), indent=1))
