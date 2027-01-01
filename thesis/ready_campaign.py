"""Main drives of the ready model. One worker per card takes the next free drive, so both cards stay busy.

usage: ready_campaign.py CARD PORT OUT STAGE        an interrupted drive is kept as .fault and repeated once
"""
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from campaign import routes
from main_score import allowed

ARMS = {a: dict(READY_GOAL=g, READY_COMMENT=c, READY_PICTURE=p) for a, g, c, p in (
    ('N0', 'target_point', '0', 'full'), ('N1', 'target_point', '1', 'full'),
    ('K0', 'command', '0', 'full'), ('K1', 'command', '1', 'full'), ('P0', 'target_point', '0', 'summary'))}
# Stage 2, W: nobody speaks, own words, words of another route, always 'red light'. Stage 3, T: taught models, see ready_learn.py.
WORDS = dict(W0='', W1='', W2='foreign', W3='red')
ARMS.update({a: dict(ARMS['N0' if a == 'W0' else 'N1'], READY_WORDS=w) for a, w in WORDS.items()})
TAUGHT = [f'T{i}-{q}' for q in (307, 431, 719) for i in (1, 2, 3, 4)]
ARMS.update({a: dict(ARMS['N0'], READY_TAUGHT=str(Path(os.environ.get('READY_CODE', '.')).parent/'ogrenme'/a/'weights.pt')) for a in TAUGHT})
# Stage 5: night, motion blur and late commands (in steps of .05 s) on the ten small routes, other wordings and the wrong turn on the twelve language routes.
HARM = dict(H0night=('N0', 'night'), H1night=('N1', 'night'), H0blur=('N0', 'blur'), H1blur=('N1', 'blur'),
            H0late5=('N0', 'late5'), H0late10=('N0', 'late10'), H0late20=('N0', 'late20'))
SPEAK = dict(Dsame=('K0', ''), Dpara=('K0', 'paraphrase'), Dwrong=('K0', 'wrong'))
ARMS.update({a: dict(ARMS[b], READY_HARM=h) for a, (b, h) in {**HARM, **SPEAK}.items()})
MAIN = ('N0', 'N1', 'K0', 'K1', 'P0')
PORTS = {28940: 0, 28840: 1, 28740: 0, 28640: 1}                       # port: card
SCALE, LIMIT = ('small', 'medium', 'large'), 2


def word_routes():
    return [r['id'] for r in json.loads(Path(__file__).with_name('language_routes.json').read_text())['routes']]


def plan():
    every = sorted(routes()[0], key=lambda s: (SCALE.index(s['scale']), s['town'], s['id']))
    row = lambda stage, s, arm: dict(stage=stage, route=s['id'], scale=s['scale'], town=s['town'], steps=s['steps'], arm=arm)
    known = {s['id']: s for s in json.loads(Path('scenarios_manifest.json').read_text())['scenarios']}
    return ([row(1, s, a) for s in every for a in MAIN]
            + [row(2, known[r], a) for a in ('W1', 'W0', 'W2', 'W3') for r in word_routes()]
            + [row(3, s, a) for a in TAUGHT for s in every if s['scale'] == 'small']
            + [row(5, known[r], a) for r in word_routes() for a in SPEAK]+[row(5, s, a) for s in every if s['scale'] == 'small' for a in HARM])


def needs(x, out):
    """The file that must exist before this drive can start: the words of another route, or the taught weights."""
    if x['arm'] in WORDS and WORDS[x['arm']] == 'foreign':
        from ready_extra import donor
        return out/'W1'/donor(x['route'], word_routes())/'end.json'
    weights = ARMS[x['arm']].get('READY_TAUGHT')
    return Path(weights) if weights else None


def free(x, out):
    return not (out/x['arm']/(x['route']+'.taken')).exists()


def waiting(todo, out):
    return any(free(x, out) for x in todo)


def claim(todo, out):
    """The first drive nobody has taken yet. Making a folder is one step, so two workers cannot both succeed."""
    for x in todo:
        need, mark = needs(x, out), out/x['arm']/(x['route']+'.taken')
        if need is not None and not need.exists():
            continue
        try:
            mark.mkdir(parents=True)
        except FileExistsError:
            continue
        return x
    return None


def settings(x, card, port):
    # Every simulator has its own traffic manager. Two drives on one would steer each other's cars.
    return dict(CUDA_VISIBLE_DEVICES=str(card), CARLA_PORT=str(port), READY_TM=str(port+20), ASTRA_ARM='ready_'+x['arm'], **ARMS[x['arm']])


def home(out, card, port):
    return out/f'card{card}-{port}'


class World:
    def __init__(self, card, port, home):
        self.card, self.port, self.home, self.proc = card, port, home, None
        home.mkdir(parents=True, exist_ok=True)

    def up(self):
        if self.proc and self.proc.poll() is None:
            return
        self.log = (self.home/'world.log').open('a')
        self.proc = subprocess.Popen([os.environ['CARLA']+'/CarlaUE4/Binaries/Linux/CarlaUE4-Linux-Shipping', '/Game/Carla/Maps/Town04',
                                      f'-graphicsadapter={self.card}', '-RenderOffScreen', '-nosound', '-quality-level=Epic',
                                      f'-carla-rpc-port={self.port}', f'-userdir={self.home}'], stdout=self.log, stderr=subprocess.STDOUT,
                                     env=dict(os.environ, VK_ICD_FILENAMES='/usr/share/vulkan/icd.d/nvidia_icd.json'))
        time.sleep(20)

    def down(self):
        if self.proc and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait()
        self.proc = None
        time.sleep(4)


def run(x, out, world, card):
    place = out/x['arm']
    env = dict(os.environ, **settings(x, card, world.port))
    for n in range(LIMIT):
        folder, t = place/x['route'], time.monotonic()
        if folder.exists():
            folder.rename(place/f"{x['route']}.fault{len(list(place.glob(x['route']+'.fault*')))}")
        world.up()
        with (place/(x['route']+'.log')).open('a') as log:
            try:
                rc = subprocess.run([os.environ['R'], 'thesis/ready_drive.py' if x.get('stage', 1) == 1 else 'thesis/ready_extra.py', 'main', str(folder), x['route']], env=env, stdout=log,
                                    stderr=subprocess.STDOUT, timeout=400+1.2*allowed(x['steps'])).returncode
            except subprocess.TimeoutExpired:
                rc = 'timeout'
        why = json.loads((folder/'end.json').read_text())['why'] if (folder/'end.json').exists() else 'FAULT'
        print(time.strftime('%H:%M'), x['arm'], x['route'], 'rc', rc, why, round(time.monotonic()-t), 's', flush=True)
        if why != 'FAULT':
            return
        world.down()


if __name__ == '__main__':
    card, port, out, stage = int(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4])
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    w, todo = World(card, port, home(out, card, port)), [x for x in plan() if x['stage'] == stage]
    try:
        while True:
            x = claim(todo, out)
            if x is None and waiting(todo, out):
                time.sleep(10)
                continue
            if x is None:
                break
            run(x, out, w, card)
    finally:
        w.down()
    print('DONE', flush=True)
