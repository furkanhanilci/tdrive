"""Our arms on the 220 routes of Bench2Drive, with the authors' evaluator, scenarios and score.

The evaluator kills every simulator of a card when a route crashes. We run a copy without that, it only ends its own.

usage: b2d.py drive CARD PORT OUT [ROUTES]     one worker, CARD is the number the simulator gives the card
       b2d.py table OUT OUT.json
"""
import json
import os
import random
import signal
import subprocess
import sys
import time
from pathlib import Path

EVALUATOR = 'Bench2Drive/leaderboard/leaderboard/leaderboard_evaluator.py'
ROUTES = 'leaderboard/data/bench2drive_split'
ARMS = dict(N1=dict(READY_COMMENT='1'), N0=dict(READY_COMMENT='0'))
PORTS = (31000, 31200, 31400, 31600)
TRIES, LIMIT = 2, 3600
BROKEN = ('Failed', 'Failed - Agent crashed', 'Failed - Simulation crashed', "Failed - Agent couldn't be set up")


def own_simulator_only(text):
    a, b = text.find('        if crashed:\n            cmd2 = "ps -ef'), text.find('        return crashed')
    if a < 0 or b < a or text.count('kill -9') != 1:
        raise ValueError('unknown version of the evaluator')
    return text[:a]+text[b:]


def jobs(names, arms=tuple(ARMS)):
    """Mixed order, so that any first part is a fair sample of the towns. Both arms drive a route one after the other."""
    names = sorted(names)
    random.Random(307).shuffle(names)
    return [(n, a) for n in names for a in arms]


def claim(todo, out):
    for name, arm in todo:
        try:
            (Path(out)/arm/(Path(name).stem+'.taken')).mkdir(parents=True)
        except FileExistsError:
            continue
        return name, arm


def result(path):
    """The record of a finished route. A crash of the simulator or the agent is no result."""
    try:
        c = json.loads(Path(path).read_text())['_checkpoint']
    except (OSError, ValueError):
        return None
    if not c['records'] or c['records'][0]['status'] in BROKEN or c['progress'][0] < c['progress'][1]:
        return None
    return c['records'][0]


def row(r):
    clean = all(not v for k, v in r['infractions'].items() if k != 'min_speed_infractions')
    return dict(ds=r['scores']['score_composed'], rc=r['scores']['score_route'], success=r['status'] in ('Completed', 'Perfect') and clean)


def kinds(r):
    """How a route went wrong. hit: touched something. held: did not arrive although it touched nothing."""
    hit = any(r['infractions'].get(k) for k in ('collisions_layout', 'collisions_pedestrian', 'collisions_vehicle'))
    return dict(held=not hit and r['status'] not in ('Completed', 'Perfect'), hit=hit)


def confirm(talks, silent):
    """Fixed before the first route: does writing a comment change how routes go wrong? Two measures, exact McNemar, Holm."""
    from analysis import compare, holm, mcnemar
    one = lambda rows, k: {r: float(v[k]) for r, v in rows.items()}
    out = {k: dict(compare(one(talks, k), one(silent, k)), p=mcnemar(one(talks, k), one(silent, k))) for k in ('held', 'hit')}
    for k, v in holm({k: v['p'] for k, v in out.items()}).items():
        out[k]['p_holm'] = v
    return out


def peer_file():
    """Per route results of UniAD and VAD from the authors' repository (CC BY-NC-ND). Used here, never published."""
    return Path(os.environ['READY_CODE']).parent/'b2d_peers.json'


def mine(command, port):
    """A simulator this worker started. The evaluator may move up a few ports when one is taken."""
    found = [c.split('=')[1] for c in command if c.startswith('-carla-rpc-port=')]
    return bool(found) and found[0].isdigit() and port <= int(found[0]) < port+100


def sweep(port):
    for p in Path('/proc').glob('[0-9]*'):
        try:
            if mine((p/'cmdline').read_bytes().decode(errors='replace').split('\0'), port):
                os.kill(int(p.name), signal.SIGKILL)
        except (OSError, ValueError):
            pass


def drive(card, port, out, limit=None):
    code, here = Path(os.environ['READY_CODE']), Path(__file__).resolve().parent
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    runner = out/f'evaluator_{port}.py'
    runner.write_text(own_simulator_only((code/EVALUATOR).read_text()))
    todo = jobs([p.name for p in (code/ROUTES).glob('*.xml')])[:None if limit is None else 2*limit]
    while True:
        x = claim(todo, out)
        if x is None:
            return
        name, arm = x
        for k in range(TRIES):
            base, t0 = out/arm/Path(name).stem, time.monotonic()
            got = Path(f'{base}.json')
            if got.exists():
                got.rename(f'{base}.fault{k}.json')
            env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(1-card), CARLA_ROOT=os.environ['CARLA'], SCENARIO_RUNNER_ROOT=str(code/'Bench2Drive/scenario_runner'), IS_BENCH2DRIVE='True',
                       ROUTES=str(code/ROUTES/name), SAVE_PATH=str(base)+'_', VK_ICD_FILENAMES='/usr/share/vulkan/icd.d/nvidia_icd.json', READY_GOAL='target_point', READY_PICTURE='full', **ARMS[arm])
            with open(f'{base}.log', 'a') as log:
                p = subprocess.Popen([os.environ['R'], '-u', str(runner), f'--routes={code/ROUTES/name}', '--repetitions=1', '--track=SENSORS', f'--checkpoint={got}', '--timeout=600',
                                      f'--agent={here/"b2d_agent.py"}', f'--agent-config={os.environ["READY_WEIGHTS"]}+agent', '--traffic-manager-seed=1', f'--port={port}',
                                      f'--traffic-manager-port={port+100}', f'--gpu-rank={card}', f'--debug-checkpoint={base}.live.txt'], env=env, cwd=code, stdout=log, stderr=subprocess.STDOUT)
                try:
                    rc = p.wait(LIMIT)
                except subprocess.TimeoutExpired:
                    p.kill()
                    rc = p.wait(60)
            sweep(port)
            r = result(got)
            print(time.strftime('%H:%M'), arm, Path(name).stem, 'rc', rc, r['status'] if r else 'FAULT', row(r) if r else '', f'{time.monotonic()-t0:.0f} s', flush=True)
            if r:
                break


def table(out):
    t = {}
    for arm in ARMS:
        for p in sorted((Path(out)/arm).glob('*.json')):
            r = None if '.fault' in p.name else result(p)
            if r:
                t.setdefault(arm, {})[p.stem] = dict(row(r), **kinds(r))
    return t


def against(ours, peers):
    """One of our arms against the published per route results of other systems, on routes both have."""
    from analysis import compare
    out = {}
    for name, rows in peers['systems'].items():
        v = {peers['routes'][i]: r for i, r in rows.items() if peers['routes'][i] in ours}
        if v:
            out[name] = {k: compare({r: float(ours[r][k]) for r in v}, {r: float(v[r][k]) for r in v}) for k in ('ds', 'success')}
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'drive':
        drive(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else None)
    else:
        from analysis import compare
        t, n = table(sys.argv[2]), lambda a, k: {r: float(v[k]) for r, v in t[a].items()}
        for a, v in t.items():
            print(a, len(v), '/ 220', {k: round(sum(n(a, k).values())/len(v), 3) for k in ('ds', 'rc', 'success', 'held', 'hit')})
        both = {a: {r: v for r, v in t[a].items() if all(r in t[b] for b in t)} for a in t}
        done = {k: compare(*[{r: float(v[k]) for r, v in both[a].items()} for a in ('N1', 'N0')]) for k in ('ds', 'success')} if len(both) == 2 and both['N1'] else {}
        if done:
            done['confirm'] = confirm(both['N1'], both['N0'])
        peers = json.loads(peer_file().read_text())
        done['peers'] = {a: against(v, peers) for a, v in t.items()}
        print(json.dumps(done, indent=1))
        Path(sys.argv[3]).write_text(json.dumps(dict(rows=t, tests=done), indent=1))
