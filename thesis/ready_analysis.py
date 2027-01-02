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

NEED, NEAR, WIDE = 30, 60., 3.5
SEEDS = (307, 431, 719)
RED = re.compile(r'\bred\b.*\blight|\blight.*\bred\b')
CAR = re.compile(r'\b(car|vehicle|van|truck|suv|ambulance|firetruck|motorcycle|police)\b')


def public(r):
    """Score and success with the lane rule of the public leaderboard. rc, contacts and red come from main_score."""
    fine = math.prod(COST[k]**n for k, n in r['contacts'].items())*COST['red']**r['red']*(1-min(1., r['wrong']))
    return dict(success=bool(r['rc'] >= 100. and not r['contacts'] and not r['red'] and r['wrong'] < .01), ds=r['rc']*fine)


def first_rules(r):
    """The same score under the first time limit and the first standstill rule."""
    return public(dict(r, **{k: r['tight'][k] for k in ('rc', 'contacts', 'red')}))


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
        # Cars parked in the map are no actors, the referee cannot see them. The shares are therefore lower bounds.
        side = 1 if 'front right' in text else -1 if 'front left' in text else 0
        if side:
            out['side_car_true'] = any(0 < f < NEAR and 0 < side*q < f+WIDE for f, q in ahead)
        else:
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


def read(rows, key):
    return {k: public(v)[key] if key in ('success', 'ds') else v[key] for k, v in rows.items()}


def full(t, arms, need):
    for a in arms:
        if len(t.get(a, {})) != need:
            raise ValueError(('not complete', a, len(t.get(a, {}))))


def learning(t, key='ds'):
    """Third question on the ten small routes. Seeds of a route are averaged first."""
    full(t, [f'T{i}-{q}' for i in (1, 2, 3, 4) for q in SEEDS], 10)
    m = {}
    for i in (1, 2, 3, 4):
        r = [read(t[f'T{i}-{q}'], key) for q in SEEDS]
        m[f'T{i}'] = {k: float(np.mean([x[k] for x in r])) for k in r[0]}
    out = {f'{a}-T1': compare(m[a], m['T1']) for a in ('T4', 'T3', 'T2')}
    zero = dict.fromkeys(m['T1'], 0.)
    out['interaction'] = compare({k: m['T4'][k]-m['T3'][k]-m['T2'][k]+m['T1'][k] for k in zero}, zero)
    if set(zero) <= set(t.get('N0', {})):
        base = {k: v for k, v in read(t['N0'], key).items() if k in zero}
        out.update({f'{a}-N0': compare(m[a], base) for a in sorted(m)})
    return out


def sentences_matter(t):
    """Words of another route, or always 'red light', against the model's own words."""
    full(t, ('W0', 'W1', 'W2', 'W3'), 12)
    return {f'{a}-W1 {name}': compare(read(t[a], key), read(t['W1'], key)) for a in ('W2', 'W3', 'W0') for name, key in (('ds', 'ds'), ('kmh', 'mean_kmh'))}


def harm(t):
    """Night, blur, late commands and other words against the same arm on the same routes. Descriptive, incomplete arms are left out."""
    from ready_campaign import HARM, SPEAK
    out = {}
    for arm, base, need in [(a, b, 10) for a, (b, _) in HARM.items()]+[(a, 'Dsame', 12) for a in SPEAK if a != 'Dsame']:
        rows = t.get(arm, {})
        if len(rows) == need and set(rows) <= set(t.get(base, {})):
            out[f'{arm}-{base}'] = {k: compare(read(rows, k), {r: v for r, v in read(t[base], k).items() if r in rows}) for k in ('ds', 'rc', 'success', 'mean_kmh')}
    return out


def rule_based(t):
    full(t, ('N0', 'RB'), NEED)
    return {f'N0-RB {k}': compare(read(t['N0'], k), read(t['RB'], k)) for k in ('ds', 'rc', 'success', 'mean_kmh')}


def by_map(t, unseen=('Town06', 'Town07')):
    """The released model never trained on these towns. Descriptive."""
    out = {}
    for arm, rows in t.items():
        out[arm] = {}
        for name, want in (('unseen', True), ('seen', False)):
            v = [dict(r, **public(r)) for r in rows.values() if (r['town'] in unseen) == want]
            if v:
                out[arm][name] = dict(n=len(v), **{k: float(np.mean([x[k] for x in v])) for k in ('ds', 'rc', 'success')})
    return out


def too_fast(rows, wanted):
    """Share of the moving time above the speed the scenario asks for. The model is never told that speed."""
    v = [r['kmh'] for r in rows if r['kmh'] >= 1.]
    return float(np.mean([x > wanted for x in v])) if v else 0.


def idle(rows, near=15.):
    """Longest standstill in seconds with no red or yellow light and nobody close ahead. Exploratory, not in the preregistration."""
    best = n = 0
    for r in rows:
        free = r['kmh'] < 1. and r['light'] not in ('Red', 'Yellow')
        if free:
            c, s = math.cos(r['yaw']), math.sin(r['yaw'])
            free = not any(0 < (a[2]-r['x'])*c+(a[3]-r['y'])*s < near and abs(-(a[2]-r['x'])*s+(a[3]-r['y'])*c) < WIDE for a in r['actors'])
        n = n+1 if free else 0
        best = max(best, n)
    return best*.05


def questions(t):
    one = lambda arm, key: read(t[arm], key)
    full(t, ('N0', 'N1', 'P0'), NEED)
    q = dict(Q1=dict(compare(one('N1', 'success'), one('N0', 'success')), p=mcnemar(one('N1', 'success'), one('N0', 'success'))),
             Q2=compare(one('P0', 'rc'), one('N0', 'rc')))
    try:
        q['Q3'] = learning(t)['T4-T1']
    except ValueError:
        pass
    # Until the third question is answered it counts as p = 1, which never helps the other two.
    for k, v in holm({**dict(Q3=1.), **{k: v['p'] for k, v in q.items()}}).items():
        if k in q:
            q[k]['p_holm'] = v
    for a, b in (('N1', 'N0'), ('K0', 'N0'), ('K1', 'K0'), ('P0', 'N0')):
        if len(t.get(a, {})) == len(t.get(b, {})) == NEED:
            q[f'{a}-{b}'] = compare(one(a, 'ds'), one(b, 'ds'))
    return q


def finished(root):
    arms = sorted(p for p in Path(root).iterdir() if p.is_dir() and not p.name.startswith('card'))
    return [f for arm in arms for f in sorted(arm.iterdir()) if (f/'end.json').exists() and '.fault' not in f.name]


def drive(f):
    import lanes
    from main_score import judge
    spec = json.loads((f/'spec.json').read_text())
    rows = [json.loads(x) for x in (f/'referee.jsonl').open()]
    return dict(judge(f), **lanes.read(f), town=spec['town'], too_fast=too_fast(rows, spec['target_kmh']), idle=idle(rows))


def table(root, workers=16):
    from multiprocessing import Pool
    folders, out = finished(root), {}
    with Pool(workers) as pool:
        for f, r in zip(folders, pool.map(drive, folders, chunksize=1)):
            out.setdefault(f.parent.name, {})[f.name] = r
    return out


if __name__ == '__main__':
    t, root = table(sys.argv[1]), Path(sys.argv[1])
    told = {}
    for a, rows in t.items():
        v = [dict(r, **{'strict_success': r['success'], 'strict_ds': r['ds'], 'first_ds': first_rules(r)['ds'], 'first_success': first_rules(r)['success']}, **public(r)) for r in rows.values()]
        print(a, len(v), ' '.join(f'{k}={np.mean([x[k] for x in v]):.2f}' for k in ('ds', 'success', 'rc', 'red', 'wrong', 'beside', 'strict_success', 'first_ds', 'first_success', 'mean_kmh', 'too_fast', 'ax_p95', 'jerk_p95')),
              'contacts', sum(sum(x['contacts'].values()) for x in v), 'why', {w: sum(x['why'] == w for x in v) for w in sorted({x['why'] for x in v})})
        said = [c for f in rows for c in sentences(root/a/f)]
        if said:
            told[a] = count(said)
            print('   sentences', told[a])
    done = {}
    for name, ask in (('main', questions), ('learning', learning), ('sentences', sentences_matter), ('harm', harm), ('rule_based', rule_based), ('by_map', by_map)):
        try:
            done[name] = ask(t)
            print(name, json.dumps(done[name], indent=1))
        except ValueError as exc:
            print(name, 'no tests yet', exc)
    Path(sys.argv[2]).write_text(json.dumps(dict(rows=t, questions=done, sentences=told), indent=1))
