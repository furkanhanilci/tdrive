"""Trains every arm. The iterative arms drive the car between their updates.

usage: rounds.py static D0 WEIGHTS BASE QUIET |  rounds.py iterate D0 WEIGHTS BASE WORLD   (CARLA running, WORLD is its pid)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from collect import specs
from correction import HEARD, load, save
from dataset import gather, join
from train import ARMS, SEEDS, budget, fit, refuse

STATIC = ('V1', 'V2', 'V3', 'S0', 'E1')          # E0 is V3, trained once


def drive(todo, out, weights, base):
    """The student drives alone. A drive that ends early keeps the states it reached."""
    env = dict(os.environ, ASTRA_ARM='thesis_'+base, ASTRA_PIPELINE='1', THESIS_LAYER=str(weights), THESIS_RECORD='1',
               THESIS_COMMAND=HEARD['V3'])
    env.pop('THESIS_BOTH', None)
    done = []
    for s in todo:
        folder = out/s['id']
        if not folder.exists():
            spec = out/(s['id']+'.spec')
            out.mkdir(parents=True, exist_ok=True)
            spec.write_text(json.dumps(s))
            with (out/(s['id']+'.log')).open('w') as log:
                rc = subprocess.run([os.environ['CPY'], 'thesis/run_route.py', os.environ['WORLD'], str(folder), str(spec)], env=env,
                                    stdout=log, stderr=subprocess.STDOUT, timeout=500).returncode
            print(s['id'], 'rc', rc, flush=True)
        if (folder/'referee.jsonl').exists():
            done.append(folder)
    if len(done) < len(todo):
        raise RuntimeError(('drives missing', len(done), len(todo)))
    return done


def turns(folder):
    """Did the command of this drive ever differ from the constant one?"""
    return any(json.loads(f.read_text())['input']['navigation']['maneuver'] != 'straight' for f in folder.glob('[0-9]*.json'))


def folders_for(arm, d0, quiet):
    """V1 learns from plans made without the command. Drives whose command never changed are the same for both."""
    if HEARD[ARMS[arm]] == 'heard':
        return list(d0)
    out = [Path(quiet)/f.name if turns(f) else f for f in d0]
    if not all(f.is_dir() for f in out):
        raise ValueError(('no recording without the command', [f.name for f in out if not f.is_dir()]))
    return out


def load_data(folders, round_, base):
    data, towns = gather(folders, round_, base=base)
    refuse(towns)
    return data


def info(arm, data, steps, round_, log):
    return dict(experiment=arm, steps=steps, round=round_, examples=len(data['x']), drives=len(set(data['group'])),
                loss_first=sum(log[:50])/len(log[:50]), loss_last=sum(log[-50:])/len(log[-50:]))


def static(arm, seed, d0, out, base):
    data = load_data(d0, 0, base)
    layer, log = fit(data, arm, seed, sum(budget(arm)))
    save(layer, out/f'{arm}-{seed}.pt', info(arm, data, sum(budget(arm)), 0, log))


def iterate(arm, seed, d0, out, base):
    parts, steps, layer = [load_data(d0, 0, base)], budget(arm), None
    for r, n in enumerate(steps):
        if r:
            todo = list(specs('round', arm, seed, r))
            folders = [out/'drives'/f'{arm}-{seed}-r{r}'/s['id'] for s in todo]
            if not (out/f'{arm}-{seed}-r{r}.pt').exists():
                folders = drive(todo, out/'drives'/f'{arm}-{seed}-r{r}', out/f'{arm}-{seed}-r{r-1}.pt', base)
            parts.append(load_data(folders, r, base))
        target = out/f'{arm}-{seed}-r{r}.pt'
        if target.exists():
            layer = load(target)[0].train()
            continue
        data = join(parts)
        layer, log = fit(data, arm, seed, n, layer)
        save(layer, target, info(arm, data, sum(steps[:r+1]), r, log))
        layer.train()


if __name__ == '__main__':
    what, d0, out, base = sys.argv[1], sorted(p for p in Path(sys.argv[2]).iterdir() if (p/'referee.jsonl').exists()), Path(sys.argv[3]), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True)
    if what == 'static':
        for arm in STATIC:
            for seed in SEEDS:
                static(arm, seed, folders_for(arm, d0, Path(sys.argv[5])), out, base)
                print(arm, seed, load(out/f'{arm}-{seed}.pt')[1], flush=True)
    else:
        os.environ['WORLD'] = sys.argv[5]
        for seed in SEEDS:
            for arm in ('E2', 'E3'):
                iterate(arm, seed, d0, out, base)
