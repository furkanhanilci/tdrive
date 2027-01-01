"""Judge of a thesis drive. Works on the referee log alone, so the same record always gives the same score."""
import json
import sys
from pathlib import Path

import numpy as np

HALF_LANE, AWAY, QUIET = 1.75, 20, 20     # m, ticks outside the lane that end a success, ticks between two contacts


class Progress:
    """Distance along the route. Only the next metres can be reached, so a parallel piece never counts."""
    def __init__(self, line, ahead=12.):
        self.line, self.ahead = np.asarray(line, float), ahead
        self.at = np.r_[0., np.cumsum(np.hypot(*np.diff(self.line, axis=0).T))]
        self.best = 0.

    def step(self, x, y):
        a, b = self.line[:-1], self.line[1:]
        d, p = b-a, np.array([x, y])
        size = np.maximum((d**2).sum(1), 1e-9)
        u = np.clip(((p-a)*d).sum(1)/size, 0, 1)
        s = self.at[:-1]+u*np.sqrt(size)
        gap = np.hypot(*(p-a-u[:, None]*d).T)
        near = (s >= self.best-self.ahead) & (s <= self.best+self.ahead)
        i = int(np.where(near, gap, np.inf).argmin())
        side = float(d[i, 0]*(y-a[i, 1])-d[i, 1]*(x-a[i, 0]))/np.sqrt(size[i])
        self.best = max(self.best, float(s[i]))
        return self.best, float(np.sign(side)*gap[i])


def contacts_of(frames):
    """Number of separate touches. Sensor frames closer than a second belong to one."""
    f = sorted(set(frames))
    return sum(1 for i, x in enumerate(f) if not i or x-f[i-1] > QUIET)


def summary(rows, line, finish):
    p = Progress(line)
    track = np.array([p.step(r['x'], r['y']) for r in rows])
    start = track[0, 0]
    v = np.array([r['kmh'] for r in rows])
    away = np.abs(track[:, 1]) > HALF_LANE
    touches = contacts_of([f for r in rows for f in r['contacts']])
    metres = float(track[-1, 0]-start)
    done = metres >= finish
    kind = [r['interface'] for r in rows]
    return dict(ticks=len(rows), metres=metres, completion=min(1., max(0., metres/finish)), finished=bool(done),
                contacts=touches, off_lane=float(away.mean()), success=bool(done and not touches and away.sum() < AWAY),
                side_rms=float(np.sqrt((track[:, 1]**2).mean())), mean_kmh=float(v.mean()), top_kmh=float(v.max()),
                standing=float((v < 1.).mean()), mrc=kind.count('MRC')/len(rows), brk=kind.count('BRK')/len(rows))


def read(folder):
    folder = Path(folder)
    spec = json.loads((folder/'spec.json').read_text())
    rows = [json.loads(x) for x in (folder/'referee.jsonl').open()]
    used = {}
    if (folder/'ticks.jsonl').exists():
        for x in (folder/'ticks.jsonl').open():
            t = json.loads(x)
            used[t['decision']['frame']] = t['interface']
    for r in rows:
        r['interface'] = used.get(r['frame'], 'NORMAL')
    # The picture after the last command has no tick of its own. A contact that ended the drive is only there.
    after = [c for r in rows if used and r['frame'] > max(used) for c in r['contacts']]
    rows = [r for r in rows if r['frame'] in used]
    if rows and after:
        rows[-1] = dict(rows[-1], contacts=after)
    return spec, rows


def judge(folder):
    spec, rows = read(folder)
    if not rows:
        return dict(id=spec['id'], arm=spec['arm'], error='no driven tick')
    return dict(id=spec['id'], arm=spec['arm'], traffic_seed=spec['traffic_seed'],
                **summary(rows, spec['line'], spec['finish_m']))


if __name__ == '__main__':
    for f in sys.argv[1:]:
        r = judge(f)
        print(json.dumps(r))
