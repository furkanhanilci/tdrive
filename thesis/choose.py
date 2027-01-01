"""Chooses the frozen planner of the thesis system. Rule fixed before the validation drives were recorded:
the full layer (V3) is trained on the same demonstrations for both, and the smaller mean distance to the teacher in Town15 wins.

usage: choose.py D0 CHECK OUT.json
"""
import json
import sys
from pathlib import Path

import numpy as np

from dataset import gather
from train import CHECK, SEEDS, STEPS, fit, refuse, score


def compare(d0, check, steps=STEPS, seeds=SEEDS):
    out = {}
    for base in ('flow', 'dit'):
        data, towns = gather(d0, 0, base=base)
        refuse(towns)
        held, towns = gather(check, 0, base=base)
        if set(towns) != {CHECK}:
            raise ValueError(('not the validation town', towns))
        before, after = zip(*(score(fit(data, 'V3', s, steps)[0], held) for s in seeds))
        # Every drive weighs the same, however many examples it gave.
        mean = lambda d: float(np.mean([d[held['group'] == g].mean() for g in np.unique(held['group'])]))
        out[base] = dict(before=mean(before[0]), after=float(np.mean([mean(a) for a in after])), seeds=[mean(a) for a in after],
                         train=len(data['x']), check=len(held['x']))
    out['chosen'] = min(('flow', 'dit'), key=lambda b: out[b]['after'])
    return out


if __name__ == '__main__':
    a, b = (sorted(p for p in Path(f).iterdir() if (p/'referee.jsonl').exists()) for f in sys.argv[1:3])
    r = compare(a, b)
    Path(sys.argv[3]).write_text(json.dumps(r, indent=1))
    print(json.dumps(r))
