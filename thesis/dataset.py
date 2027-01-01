"""Labelled examples from driven folders. The teacher reads the referee log, the slots are the driver's own."""
import json
import math
from pathlib import Path

import numpy as np

from correction import BLOCKS
from observations import PATH_SCALE
from route_judge import Progress
from teacher import expert


def examples(folder, base='dit'):
    """One example per keyframe of a recorded drive. An expert drive holds the plan of both planners."""
    folder = Path(folder)
    spec = json.loads((folder/'spec.json').read_text())
    progress, truth = Progress(spec['line']), {}
    for line in (folder/'referee.jsonl').open():
        r = json.loads(line)
        truth[r['frame']] = dict(r, driven=progress.step(r['x'], r['y'])[0])
    out = []
    for f in sorted(folder.glob('[0-9]*.json'), key=lambda p: int(p.stem)):
        d = json.loads(f.read_text())
        plan, now = d.get('forecast', {}), truth.get(int(f.stem))
        if 'slots' not in plan or now is None:
            continue
        want = expert(now, spec['line'], spec['junction'], spec['target_kmh'], now['driven'])
        path = plan['frozen'] if base == plan['single'] else plan['also']
        x = np.array(plan['slots'])
        x[BLOCKS['path']] = (np.array(path)/PATH_SCALE).ravel()
        out.append(dict(x=x, visual=plan['visual'], path=path, want=want, kmh=now['kmh'], frame=int(f.stem)))
    return spec, out


def thin(rows, most_still=5):
    """A standing car gives the same picture again and again. Keep the first few."""
    kept, still = [], 0
    for r in rows:
        still = still+1 if r['kmh'] < 1. else 0
        if still <= most_still:
            kept.append(r)
    return kept


def gather(folders, round_=0, most=80, base='dit'):
    """Arrays for training. `most` evenly spaced examples per drive, so that no drive weighs more."""
    rows, groups, towns = [], [], set()
    for f in folders:
        spec, r = examples(f, base)
        r = thin(r)
        if len(r) > most:
            r = [r[i] for i in np.linspace(0, len(r)-1, most).round().astype(int)]
        towns.add(spec['town'])
        rows += r
        groups += [str(f)]*len(r)
    a = {k: np.array([r[k] for r in rows], np.float32) for k in ('x', 'visual', 'path', 'want')}
    return dict(a, round=np.full(len(rows), round_), group=np.array(groups)), sorted(towns)


def join(parts):
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
