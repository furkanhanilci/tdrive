"""Run the unchanged driving workers on the common labelled scenes. No simulator, no vehicle, no feedback.

usage: offline_scenes.py SCENES OUT [every]     truth.npz stays unread here, the workers never get its path
"""
import contextlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from continuous_runtime import wait, workers
from generation import nav, publish

KEEP = ('decision', 'forecast', 'abstain', 'scores', 'horizons', 'tracks', 'world', 'flow', 'dit')


def scenes(root, every=1):
    return sorted(p.parent for p in Path(root).glob('*/*/*/meta.json'))[::every]


def main(root, out, every=1):
    os.environ.update(ASTRA_PIPELINE='1')
    os.environ.setdefault('ASTRA_ARM', 'full')
    out.mkdir(parents=True, exist_ok=True)
    todo = [s for s in scenes(root, every) if not (out/('-'.join(s.parts[-3:])+'.json')).exists()]
    logs = out/time.strftime('log-%H%M%S')
    logs.mkdir()
    world = int(os.environ.get('WORLD', os.getpid()))
    shm = Path(tempfile.mkdtemp(dir='/dev/shm', prefix='offline-'))
    try:
        with workers(world, logs) as proc, contextlib.ExitStack() as stack:
            models = {k: proc[k] for k in ('flow', 'heads', 'vision')}
            env = dict(os.environ, PYTHONPATH='scripts:src', CUDA_VISIBLE_DEVICES='')
            policy = subprocess.Popen([os.environ['PY'], '-u', 'scripts/offline_policy.py'], env=env, text=True,
                                      stdin=subprocess.PIPE, stderr=stack.enter_context((logs/'policy.err').open('x')))
            stack.callback(policy.wait, 20)
            stack.callback(policy.stdin.close)
            for n, scene in enumerate(todo, 1):
                start = time.monotonic()
                meta = json.loads((scene/'meta.json').read_text())
                # The workers want increasing generations. Recorded frames restart in every town.
                frame = n*1000
                folder = shm/str(frame)
                folder.mkdir()
                target = dict(meta['navigation'], frame=frame)
                for age in (0, 10, 20, 30):
                    relabel(scene/f'scene_occluded_ped_{age}.npz', folder/f'scene_occluded_ped_{age}.npz', frame-age,
                            nav(target, frame)[2])
                publish(folder/'input.json', dict(
                    frame=frame, capture_ns=time.monotonic_ns(), previous_steer=0., target_kmh=50, arm=os.environ['ASTRA_ARM'],
                    navigation=target))
                for p in (*models.values(), policy):
                    print(json.dumps(str(folder)), file=p.stdin, flush=True)
                wait(dict(models, policy=policy), [folder/(k+'.done') for k in (*models, 'policy')], time.monotonic()+240)
                row = {k: json.loads((folder/(k+'.json')).read_text()) for k in KEEP if (folder/(k+'.json')).exists()}
                row.update(scene=str(scene), meta=meta, policy=json.loads((folder/'policy.done').read_text()))
                if (folder/'bev.npy').exists():
                    shutil.copyfile(folder/'bev.npy', out/('-'.join(scene.parts[-3:])+'.npy'))
                publish(out/('-'.join(scene.parts[-3:])+'.json'), row)
                shutil.rmtree(folder)
                if n < 4 or not n % 25:
                    print(n, len(todo), scene.parts[-3:], round(time.monotonic()-start, 2), 's', row['policy']['error'], flush=True)
    finally:
        shutil.rmtree(shm, ignore_errors=True)


def relabel(src, dst, frame, command):
    import numpy as np
    with np.load(src) as z:
        np.savez(dst, **dict({k: z[k] for k in z.files}, frame=frame, command=command))


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1)
