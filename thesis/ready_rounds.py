"""Works through the learning arms one after the other on one card: drive, label, teach, drive again.

usage: ready_rounds.py CARD PORT OUT ARM-SEED...       OUT/D0 holds the 20 expert drives. Finished steps are not repeated.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from ready_learn import schedule

TRIES = 4


def jobs(arm, seed, out):
    home, groups, todo = out/f'{arm}-{seed}', [], []
    for n, r in enumerate(schedule(arm, seed)):
        groups = groups+[[out/'D0'/s['id'] for s in r['expert']] if r['expert'] else [home/f'r{n}'/'drives'/s['id'] for s in r['own']]]
        todo.append(dict(arm=arm, seed=seed, round=n, out=home/f'r{n}', drive=r['own'], groups=groups,
                         before=home/f'r{n-1}'/'weights.pt' if n else None))
    return todo


def call(args, log, env, limit):
    with log.open('a') as f:
        return subprocess.run([os.environ['R'], 'thesis/ready_learn.py', *map(str, args)], env=dict(os.environ, **env), stdout=f, stderr=subprocess.STDOUT, timeout=limit).returncode


def work(j, world, card):
    env = dict(CUDA_VISIBLE_DEVICES=str(card), CARLA_PORT=str(world.port), READY_TM=str(world.port+20), ASTRA_ARM='ready_learn', READY_GOAL='target_point', READY_COMMENT='0')
    if (j['out']/'weights.pt').exists():
        return
    (j['out']/'drives').mkdir(parents=True, exist_ok=True)
    for s in j['drive']:
        place = j['out']/'drives'/s['id']
        for n in range(2):
            if (place/'seen.jsonl').exists() and (place/'done').exists():
                break
            if place.exists():
                place.rename(place.with_name(f'{place.name}.fault{n}-{int(time.time())}'))
            world.up()
            spec = place.with_suffix('.json')
            spec.write_text(json.dumps(s))
            rc = call(['drive', place, spec, j['before']], place.with_suffix('.log'), env, 900)
            rows = sum(1 for _ in (place/'seen.jsonl').open()) if (place/'seen.jsonl').exists() else 0
            print(time.strftime('%H:%M'), s['id'], 'rc', rc, 'rows', rows, flush=True)
            # A contact ends a drive early. What the student did before it is what this method wants to learn from.
            if rows >= 10:
                (place/'done').touch()
            else:
                world.down()
        else:
            if not (place/'done').exists():
                raise RuntimeError(('no recording', s['id']))
    world.down()                                          # teaching needs the memory of the simulator
    # CARLA and CUDA number the two cards the other way round, so the card with room for teaching is named on its own.
    env.update(CUDA_VISIBLE_DEVICES=os.environ.get('READY_TEACH', str(card)), PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True')
    for n in range(TRIES):
        rc = call(['train', j['arm'], j['seed'], j['round'], j['out'], j['before'] or '-', *[','.join(map(str, g)) for g in j['groups']]], j['out']/'train.log', env, 3600)
        print(time.strftime('%H:%M'), j['arm'], j['seed'], 'round', j['round'], 'taught, rc', rc, flush=True)
        if not rc:
            return
        time.sleep(120)
    raise RuntimeError('training failed')


if __name__ == '__main__':
    from ready_campaign import World
    card, port, out = int(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    w = World(card, port, out/f'card{card}-{port}')
    try:
        for name in sys.argv[4:]:
            arm, seed = name.split('-')
            todo = jobs(arm, int(seed), out)
            for j in todo:
                work(j, w, card)
            shutil.copy(todo[-1]['out']/'weights.pt', out/name/'weights.part')
            (out/name/'weights.part').replace(out/name/'weights.pt')
            print(time.strftime('%H:%M'), name, 'READY', flush=True)
    finally:
        w.down()
    print('DONE', flush=True)
