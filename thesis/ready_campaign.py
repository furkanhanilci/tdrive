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

ARMS = {a: dict(READY_GOAL=g, READY_COMMENT=c, READY_PICTURE=p) for a, g, c, p in (
    ('N0', 'target_point', '0', 'full'), ('N1', 'target_point', '1', 'full'),
    ('K0', 'command', '0', 'full'), ('K1', 'command', '1', 'full'), ('P0', 'target_point', '0', 'summary'))}
PORTS = {28940: 0, 28840: 1, 28740: 0, 28640: 1}                       # port: card
SCALE, LIMIT = ('small', 'medium', 'large'), 2


def plan():
    every = sorted(routes()[0], key=lambda s: (SCALE.index(s['scale']), s['town'], s['id']))
    return [dict(stage=1, route=s['id'], scale=s['scale'], town=s['town'], steps=s['steps'], arm=a) for s in every for a in ARMS]


def claim(todo, out):
    """The first drive nobody has taken yet. Making a folder is one step, so two workers cannot both succeed."""
    for x in todo:
        mark = out/x['arm']/(x['route']+'.taken')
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
                rc = subprocess.run([os.environ['R'], 'thesis/ready_drive.py', 'main', str(folder), x['route']], env=env, stdout=log,
                                    stderr=subprocess.STDOUT, timeout=300+2*x['steps']).returncode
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
            if x is None:
                break
            run(x, out, w, card)
    finally:
        w.down()
    print('DONE', flush=True)
