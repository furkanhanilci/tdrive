"""Judge of the offline comparisons. Reads the truth the workers never saw.

usage: offline_report.py RESULTS REPORT.json
"""
import json
import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

from event_judge import footprint, intersection

FAMILIES = ('flow', 'dit', 'geo')


def to_body(pose, x, y):
    c, s = math.cos(pose[2]), math.sin(pose[2])
    dx, dy = np.asarray(x)-pose[0], np.asarray(y)-pose[1]
    return c*dx+s*dy, c*dy-s*dx


def future(ego):
    """Recorded path of the expert at .5 to 4 s, in body axes of the first row."""
    x, y = to_body(ego[0, 1:4], ego[1:, 1], ego[1:, 2])
    return np.c_[x, y, np.unwrap(ego[:, 3])[1:]-ego[0, 3]]


def displacement(path, truth):
    d = np.hypot(*(np.asarray(path)[:, :2]-truth[:, :2]).T)
    return float(d.mean()), float(d[-1])


def collides(path, me, actors):
    """Box of the car on `path` against the recorded box of every actor at the same time."""
    x0, y0, h0, half, wide = me
    c, s = math.cos(h0), math.sin(h0)
    boxes = [footprint(x0+c*x-s*y, y0+s*x+c*y, h0+h, half, wide) for x, y, h in np.vstack((np.zeros(3), path))]
    for a in actors:
        if np.hypot(a[:, 1]-x0, a[:, 2]-y0).min() > 80.:
            continue
        other = [footprint(r[1], r[2], r[3], max(r[7], .2), max(r[8], .2)) for r in a]
        if intersection(boxes[0], other[0]) > 0:
            continue
        if any(intersection(b, o) > 0 for b, o in zip(boxes[1:], other[1:])):
            return True
    return False


def leaves_lane(path, lane, limit=1.):
    """`lane` is the true centre line in body axes."""
    p, a, b = np.asarray(path)[:, None, :2], lane[None, :-1], lane[None, 1:]
    u = np.clip(((p-a)*(b-a)).sum(-1)/np.maximum(((b-a)**2).sum(-1), 1e-9), 0, 1)
    return bool(np.hypot(*np.moveaxis(p-a-u[..., None]*(b-a), -1, 0)).min(1).max() > limit)


def best_of(cost, pool, budget):
    """Expected lowest cost of `budget` candidates drawn from `pool` without replacement, exact."""
    c = np.sort(np.asarray(cost)[list(pool)])
    n = len(c)
    weight = np.array([math.comb(n-1-i, budget-1) for i in range(n)])/math.comb(n, budget)
    return float(c@weight)


def intervals(values, groups, repeats=10000, seed=307):
    """95 % interval of the mean. Whole drives are drawn, their scenes are not independent."""
    values, groups = np.asarray(values, float), np.asarray(groups)
    keys, where = np.unique(groups, return_inverse=True)
    total, count = np.bincount(where, values), np.bincount(where)
    pick = np.random.default_rng(seed).integers(len(keys), size=(repeats, len(keys)))
    mean = total[pick].sum(1)/count[pick].sum(1)
    return [float(q) for q in np.percentile(mean, [2.5, 97.5])]


def scene(row):
    """Every number the tables need from one recorded scene."""
    from continuous_policy import usable_segments
    from generation import nav
    from mapfree import Corridor, admissible, follow_borders, SELECTION_KNOTS
    folder = Path(row['scene'])
    with np.load(folder/'truth.npz') as z:
        ego, actors, lane = z['ego'], np.moveaxis(z['actors'], 1, 0), z['lane']
    truth, me = future(ego), ego[0, [1, 2, 3, 7, 8]]
    line = np.c_[to_body(me[:3], lane[:, 0], lane[:, 1])]
    pools = row.get('forecast', {}).get('pools')
    d = row.get('decision', {})
    speed = float(np.hypot(*ego[0, 5:7]))
    kind = 'dur' if truth[-1, 0] < 2. else 'kavsak' if lane[:max(2, int(truth[-1, 0])), 2].any() else \
        'viraj' if abs(truth[-1, 2]) > math.radians(8) else 'duz'
    out = dict(id='-'.join(folder.parts[-3:]), group='-'.join(folder.parts[-3:-1]), town=row['meta']['town'],
               sky=row['meta']['sky'], kind=kind, speed=speed,
               state='fren' if d.get('emergency') else 'dur' if d.get('fallback') else 'plan' if d.get('path') else 'yok')
    if pools is None:
        return out
    paths = np.array([p for f in FAMILIES for p in pools[f]])
    with np.load(folder/'scene_occluded_ped_0.npz') as z:
        image, hist = z['arr_0'], z['hist'][-1]
    road, _, ok = Corridor().read(image, tuple(hist[:3]), nav(row['meta']['navigation'], row['meta']['frame'])[0])
    if ok:
        road = follow_borders(image, road)
    valid = [bool(ok and min(np.diff(np.r_[0, p[:, 0]])) >= -.05 and admissible(p, road, speed, SELECTION_KNOTS)
                  and usable_segments(p)) for p in paths]
    middle = [float(abs(p[:, 1]-np.interp(p[:, 0], *road.T)).mean()) for p in paths]
    follows = not leaves_lane(truth, line)                     # the expert neither changes lane nor turns off
    score = [displacement(p, truth) for p in paths]
    out.update(ade=[s[0] for s in score], fde=[s[1] for s in score], valid=valid, middle=middle,
               progress=[float(p[-1, 0]) for p in paths], hit=[collides(p, me, actors) for p in paths],
               out=[leaves_lane(p, line) for p in paths] if follows else None,
               expert=dict(hit=collides(truth, me, actors), metres=float(truth[-1, 0])))
    if out['state'] == 'plan':
        last, path = d['attempts'][-1], np.array(d['path'])
        out.update(pick=FAMILIES.index(last['source'])*6+last['index'], retries=len(d['attempts'])-1,
                   chosen=dict(ade=displacement(path, truth)[0], fde=displacement(path, truth)[1],
                               hit=collides(path, me, actors), out=leaves_lane(path, line) if follows else None))
    return out


def pools_table(rows):
    """Families alone and together, with their natural number of candidates and with six each."""
    table = []
    for n in (1, 2, 3):
        for combo in combinations(range(3), n):
            pool = [6*f+i for f in combo for i in range(6)]
            line = dict(pool='+'.join(FAMILIES[f] for f in combo), n=len(rows))
            for name, budget in (('natural', len(pool)), ('six', 6)):
                v = [best_of(r['ade'], pool, budget) for r in rows]
                line[name] = dict(min_ade=float(np.mean(v)), ci=intervals(v, [r['group'] for r in rows]))
            line['hit'] = float(np.mean([np.mean(np.array(r['hit'])[pool]) for r in rows]))
            lane = [np.mean(np.array(r['out'])[pool]) for r in rows if r['out'] is not None]
            line['out'] = float(np.mean(lane)) if lane else None
            table.append(line)
    return table


def rules(r):
    """Simple choices among the candidates that pass the same camera screen as M11. Reference only, never driven."""
    ok = [i for i in range(18) if r['valid'][i]] or list(range(18))
    flow = [i for i in ok if i < 6]
    return dict(first_flow=[(flow or ok)[0]], random=ok, centre=[min(ok, key=lambda i: r['middle'][i])],
                fastest=[max(ok, key=lambda i: r['progress'][i])], best=[min(range(18), key=lambda i: r['ade'][i])])


def selector_table(rows):
    """On the same scenes: M11 as driven, its raw candidate, simple rules and the best candidate in hindsight."""
    rows = [r for r in rows if r['state'] == 'plan']
    groups, table = [r['group'] for r in rows], []

    def add(name, ade, hit, lane):
        lane = [x for x in lane if x is not None]
        best = [min(r['ade']) for r in rows]
        loss = [a-b for a, b in zip(ade, best)]
        table.append(dict(selector=name, n=len(rows), ade=float(np.mean(ade)), ci=intervals(ade, groups),
                          loss=float(np.mean(loss)), loss_ci=intervals(loss, groups), hit=float(np.mean(hit)),
                          out=float(np.mean(lane)) if lane else None))
    add('m11', *[[r['chosen'][k] for r in rows] for k in ('ade', 'hit', 'out')])
    take = dict(m11_raw=[[r['pick']] for r in rows])
    for name in ('first_flow', 'random', 'centre', 'fastest', 'best'):
        take[name] = [rules(r)[name] for r in rows]
    for name, picks in take.items():
        add(name, *[[None if r[k] is None else float(np.mean(np.array(r[k])[p])) for r, p in zip(rows, picks)]
                    for k in ('ade', 'hit', 'out')])
    return table


def main(results, report):
    from multiprocessing import Pool
    files = sorted(Path(results).glob('Town*.json'))
    with Pool(8) as pool:
        rows = pool.map(_read, files, chunksize=4)
    judged = [r for r in rows if 'ade' in r]
    count = lambda key, r=rows: {k: sum(x[key] == k for x in r) for k in sorted({x[key] for x in r})}
    doc = dict(scenes=len(rows), drives=len({r['group'] for r in rows}), judged=len(judged),
               state=count('state'), kind=count('kind'), sky=count('sky'), town=count('town'),
               expert_hit=sum(r['expert']['hit'] for r in judged),
               pools=pools_table(judged), selector=selector_table(judged),
               by_kind={k: dict(n=len(v), pools=pools_table(v), selector=selector_table(v)) for k in ('dur', 'duz', 'viraj', 'kavsak')
                        for v in [[r for r in judged if r['kind'] == k]] if sum(r['state'] == 'plan' for r in v) > 9},
               picked={f: sum(r['state'] == 'plan' and r['pick']//6 == i for r in judged) for i, f in enumerate(FAMILIES)})
    Path(report).write_text(json.dumps(dict(doc, rows=rows), indent=1))
    return doc


def _read(f):
    return scene(json.loads(f.read_text()))


if __name__ == '__main__':
    print(json.dumps({k: v for k, v in main(*sys.argv[1:3]).items() if k != 'by_kind'}, indent=1))
