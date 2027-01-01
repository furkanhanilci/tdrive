"""Driving score of a main route from the referee log. A local score in the manner of the CARLA leaderboard, not that ranking."""
import json
import sys
from pathlib import Path

import numpy as np

from route_judge import HALF_LANE, QUIET, Progress

COST = dict(walker=.50, vehicle=.60, static=.65, red=.70)
STUCK_S, STUCK_M, NEAR = 15., 1., 15.


def finish(line, metres):
    """Station at which a route is done. The line can be a few metres shorter than its listed length."""
    return min(float(metres), float(Progress(line).at[-1]))-1.


def touches(rows):
    """Contacts per kind. Frames of one touch closer than a second are one."""
    last, count = {}, {}
    seen = sorted({(f, k) for r in rows for f, k in r['contacts']})
    for f, k in seen:
        k = k if k in COST else 'static'
        if k not in last or f-last[k] > QUIET:
            count[k] = count.get(k, 0)+1
        last[k] = f
    return count


def track_of(rows, line):
    p = Progress(line)
    return np.array([p.step(r['x'], r['y']) for r in rows])


def red_crossings(rows, line, junction):
    """Front bumper enters a junction while its light was red half a second ago and still is or has just been left."""
    if junction is None:
        return 0
    at = np.r_[0., np.cumsum(np.hypot(*np.diff(np.asarray(line, float), axis=0).T))]
    j = np.asarray(junction, bool)
    starts = at[1:][j[1:] & ~j[:-1]]
    front, n = track_of(rows, line)[:, 0]+2.46, 0
    for s in starts:
        i = np.flatnonzero((front[1:] >= s) & (front[:-1] < s))
        n += bool(len(i) and any(r['light'] == 'Red' for r in rows[max(0, i[0]-10):i[0]+2]) and rows[i[0]]['kmh'] > 1.)
    return int(n)


def held(r, line, station):
    """A red light or a slow road user close ahead is a reason to stand."""
    if r['light'] in ('Red', 'Yellow'):
        return True
    for a in r.get('actors', []):
        p = Progress(line, NEAR+3.)
        p.best = station
        s, side = p.step(a[2], a[3])
        if np.hypot(a[2]-r['x'], a[3]-r['y']) < NEAR and abs(side) < 2.2 and s >= station:
            return True
    return False


def allowed(steps):
    """Steps a drive may take. The listed time has no room for a red light, it stays as the limit of tight()."""
    return 2*steps+1800


def stuck(rows, line, seconds=STUCK_S):
    """Less than a metre in that time with nothing to wait for."""
    need = int(seconds/.05)
    if len(rows) < need:
        return False
    s = [r['s'] for r in rows] if 's' in rows[0] else track_of(rows, line)[:, 0]
    return bool(s[-1]-s[-need] < STUCK_M and not any(held(r, line, s[-1]) for r in rows[-need::10]))


def score(rows, line, junction, metres, start=None):
    """`start` is the station the route began at. Rows begin with the first decision, a few metres after a rolling start."""
    t = track_of(rows, line)
    step = np.diff(t[:, 0], prepend=t[0, 0])
    driven = float(t[-1, 0]-(t[0, 0] if start is None else start))
    away = float(step[np.abs(t[:, 1]) > HALF_LANE].sum()/max(metres, 1e-9))
    hit, red = touches(rows), red_crossings(rows, line, junction)
    penalty = float(np.prod([COST[k]**n for k, n in hit.items()]))*COST['red']**red*(1-min(1., away))
    rc = 100*min(1., max(0., driven/max(metres-1., 1e-9)))
    v = np.array([r['kmh'] for r in rows])
    ax, ay = (np.array([r.get(k, 0.) for r in rows]) for k in ('ax', 'ay'))
    jerk = np.diff(np.convolve(ax, np.ones(5)/5, 'valid'))/.05 if len(ax) > 6 else np.zeros(1)
    kind = [r.get('interface') for r in rows]
    return dict(rc=rc, penalty=penalty, ds=rc*penalty, success=bool(rc >= 100. and not hit and not red and away < .01),
                contacts=hit, red=red, off_lane=away, km=driven/1000, ticks=len(rows), mean_kmh=float(v.mean()),
                side_rms=float(np.sqrt((t[:, 1]**2).mean())), jerk_p95=float(np.percentile(np.abs(jerk), 95)),
                ax_p95=float(np.percentile(np.abs(ax), 95)), ay_p95=float(np.percentile(np.abs(ay), 95)),
                standing=float((v < 1.).mean()), mrc=kind.count('MRC')/len(rows), brk=kind.count('BRK')/len(rows))


def tight(rows, line, junction, metres, steps, start=None):
    """Score under the first rules: the listed time, and the end after fifteen seconds of standing on a free road."""
    rows = rows[:steps]
    for n in range(100, len(rows)+1, 100):
        if stuck(rows[max(0, n-400):n], line):
            rows = rows[:n]
            break
    s = score(rows, line, junction, metres, start)
    return {k: s[k] for k in ('rc', 'ds', 'success', 'contacts', 'red', 'off_lane', 'ticks')}


def judge(folder):
    folder = Path(folder)
    spec = json.loads((folder/'spec.json').read_text())
    used = {}
    if (folder/'ticks.jsonl').exists():
        for x in (folder/'ticks.jsonl').open():
            t = json.loads(x)
            used[t['decision']['frame']] = t
    rows = [json.loads(x) for x in (folder/'referee.jsonl').open()]
    first = min(used) if used else 0
    rows = [dict(r, interface=used.get(r['frame'], {}).get('interface')) for r in rows if r['frame'] >= first]
    end = json.loads((folder/'end.json').read_text()) if (folder/'end.json').exists() else dict(why='no end record')
    what = rows, spec['line'], spec['junction'], finish(spec['line'], spec['length_m'])+1.
    return dict(id=spec['id'], arm=spec['arm'], layer=spec.get('layer'), why=end['why'], events=end.get('events'), **score(*what, start=0.),
                tight=tight(*what, spec['steps'], start=0.) if 'steps' in spec else None)


if __name__ == '__main__':
    for f in sys.argv[1:]:
        print(json.dumps(judge(f)))
