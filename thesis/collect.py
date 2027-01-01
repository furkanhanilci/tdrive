"""Drives that training needs. Lists are fixed here, before any drive.

usage: collect.py FOLDER expert | check | round ARM SEED ROUND
"""
import json
import sys
import zlib
from pathlib import Path

from pilot import KINDS

SKIES = ('dry', 'rain', 'glare', 'dusk')
NAMES = ('straight', 'left', 'right', 'junction', 'lead', 'dense')
# The small budget of the plan: 20 drives, 5 to check on, 4 in every later round.
COUNT = dict(expert=20, check=5, round=4)


def specs(what, *tag):
    town, first = ('Town15', 500) if what == 'check' else ('Town12', 1000)
    if what == 'round':
        # Same roads for both iterative arms, other roads in every round.
        first = 2000+100*SEED_ORDER.index(int(tag[1]))+10*int(tag[2])
    for i in range(COUNT[what]):
        k = dict(KINDS[NAMES[(i+(int(tag[2]) if tag else 0)) % len(NAMES)]])
        k.pop('green', None)
        name = '-'.join(['drive', what, *map(str, tag), f'{i:02d}'])
        yield dict(id=name, town=town, seed=first+i, traffic_seed=zlib.crc32(f'{what}{first+i}'.encode()) % 10000,
                   weather=SKIES[i % 4], target_kmh=50, ticks=640, **k, **({} if what == 'round' else dict(driver='expert')))


SEED_ORDER = (307, 431, 719)

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for s in specs(*sys.argv[2:]):
        (out/(s['id']+'.json')).write_text(json.dumps(s))
