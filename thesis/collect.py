"""Drives that training needs. Lists are fixed here, before any drive.

usage: collect.py FOLDER expert | recover | check | round ARM SEED ROUND
"""
import json
import sys
import zlib
from pathlib import Path

from pilot import KINDS

SKIES = ('dry', 'rain', 'glare', 'dusk')
TURN = dict(finish_m=130, traffic=8)
ROADS = dict(KINDS, turn_left=dict(TURN, kind='turn_left'), turn_right=dict(TURN, kind='turn_right'))
NAMES = ('turn_left', 'straight', 'turn_right', 'left', 'lead', 'right', 'junction', 'turn_left', 'turn_right', 'dense')
# The small budget of the plan: 20 drives, 5 to check on, 4 in every later round.
COUNT = dict(expert=20, recover=12, check=5, round=4)


def specs(what, *tag):
    town, first = ('Town15', 500) if what == 'check' else ('Town12', 1000)
    if what == 'recover':
        first = 1500
    if what == 'round':
        # Same roads for both iterative arms, other roads in every round.
        first = 2000+100*SEED_ORDER.index(int(tag[1]))+10*int(tag[2])
    for i in range(COUNT[what]):
        k = dict(ROADS[NAMES[(i+(4*int(tag[2])-4 if tag else 0)) % len(NAMES)]])
        # A turn that waits at a red light all the time teaches no turn. Every other road keeps its real lights.
        k['green'] = k['kind'].startswith('turn')
        name = '-'.join(['drive', what, *map(str, tag), f'{i:02d}'])
        yield dict(id=name, town=town, seed=first+i, traffic_seed=zlib.crc32(f'{what}{first+i}'.encode()) % 10000,
                   weather=SKIES[i % 4], target_kmh=50, ticks=480, **k, **({} if what == 'round' else dict(driver='expert')), **(dict(disturb=True) if what == 'recover' else {}))


SEED_ORDER = (307, 431, 719)

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for s in specs(*sys.argv[2:]):
        (out/(s['id']+'.json')).write_text(json.dumps(s))
