"""The locked main drives. Seed 307 drives all thirty routes, the other seeds and the learning arms drive the ten small ones.
Stage 3 is the separate language test on twelve other routes.

usage: campaign.py WORLD OUT WEIGHTS BASE STAGE     finished drives are skipped, an interrupted one is kept and repeated
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from correction import HEARD
from train import ARMS, SEEDS

MAIN = ('V1', 'V2', 'V3', 'S0')
LEARN = ('E1', 'E2', 'E3')                       # E0 is V3
LIMIT = 2                                        # simulator faults allowed per drive


def routes():
    doc = json.loads(Path('scenarios_manifest.json').read_text())['scenarios']
    ids = {i if isinstance(i, str) else i['id'] for i in json.loads(Path('v2_6h_core_ids.json').read_text())['subsets']['B']}
    every = sorted((s for s in doc if s['id'] in ids and 'marathon' not in s['id']), key=lambda s: (s['town'], s['id']))
    return every, [s for s in every if s['scale'] == 'small']


def plan(base):
    every, small = routes()
    row = lambda a, s, r, stage: dict(command=HEARD[ARMS[a]], say=None, name=f'{a}-{s}', route=r['id'], town=r['town'], stage=stage, arm='thesis_'+base,
                                      layer=f'{a}-{s}-r3.pt' if a in ('E2', 'E3') else f'{a}-{s}.pt')
    out = []
    for r in every:
        out += [row(a, 307, r, 1) for a in MAIN]+[dict(name='RB', route=r['id'], town=r['town'], stage=1, arm='rb2', layer=None, command=None, say=None)]
    for r in small:
        out += [row(a, s, r, 2) for s in SEEDS for a in LEARN]+[row(a, s, r, 2) for s in SEEDS[1:] for a in MAIN]
    spoken = {r['id'] for r in json.loads(Path(__file__).with_name('language_routes.json').read_text())['routes']}
    doc = json.loads(Path('scenarios_manifest.json').read_text())['scenarios']
    for r in sorted((s for s in doc if s['id'] in spoken), key=lambda s: (s['town'], s['id'])):
        # Own names, so that these drives can never enter the main comparison.
        out += [dict(row(a, s, r, 3), name=f'D-{a}-{s}') for s in SEEDS for a in ('V1', 'V2')]
        out += [dict(row('V2', 307, r, 3), name=f'D-V2-307.{c}', say=c) for c in ('paraphrase', 'wrong')]
    return out


def main(world, out, weights, base, stage):
    for x in plan(base):
        if x['stage'] != stage:
            continue
        place = out/x['name']
        place.mkdir(parents=True, exist_ok=True)
        folder = place/x['route']
        if (folder/'end.json').exists():
            continue
        tries = len(list(place.glob(x['route']+'.fault*')))
        if folder.exists():
            folder.rename(place/f"{x['route']}.fault{tries}")
            tries += 1
        if tries >= LIMIT:
            print('SKIP', x['name'], x['route'], 'faults', tries, flush=True)
            continue
        env = {k: v for k, v in os.environ.items() if not k.startswith('THESIS_')}
        env.update(ASTRA_ARM=x['arm'], ASTRA_PIPELINE='1')
        if x['layer']:
            env.update(THESIS_LAYER=str(weights/x['layer']), THESIS_COMMAND=x['command'], THESIS_SAY=x['say'] or '')
        t = time.monotonic()
        with (place/(x['route']+'.log')).open('a') as log:
            try:
                rc = subprocess.run([os.environ['CPY'], 'thesis/run_main.py', str(world), str(folder), x['route']], env=env, stdout=log,
                                    stderr=subprocess.STDOUT, timeout=3600).returncode
            except subprocess.TimeoutExpired:
                rc = 'timeout'
        why = json.loads((folder/'end.json').read_text())['why'] if (folder/'end.json').exists() else 'no end'
        print(x['name'], x['route'], 'rc', rc, why, round(time.monotonic()-t), 's', flush=True)
        if not Path(f'/proc/{world}').exists():
            raise SystemExit('CARLA stopped')


if __name__ == '__main__':
    main(int(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], int(sys.argv[5]))
