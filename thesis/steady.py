"""Loop of the rule based arm: one decision in every tick, on the picture of that tick.

The simulator waits for it, so the arm has no delay at all. The learned arms drive plans about a second old.
That favours the rule based arm and is said with its result.
"""
import json
import os
import tempfile
import time
from pathlib import Path

import numpy as np

from generation import publish


def loop_of(arm):
    """The pipeline for the learned arms, this loop for the rule based ones. Call before the processes start."""
    if arm.startswith('rb'):
        os.environ.pop('ASTRA_PIPELINE', None)
        return drive
    from async_pipeline import drive as pipeline
    return pipeline


def drive(root, args, spec, proc, writer, clips, meta, health, observe, contacts, video, f, started, manifest):
    from async_pipeline import wait
    arm = os.environ['ASTRA_ARM']
    try:
        for n in range(args.ticks):
            past, frame = clips[-1], meta['frame']
            meta.update(arm=arm, target_kmh=spec['target_kmh'])
            with tempfile.TemporaryDirectory(dir=root) as name:
                folder = Path(name)
                for age in (0, 10, 20, 30):
                    np.savez(folder/f'scene_occluded_ped_{age}.npz', **clips[-1-age])
                publish(folder/'input.json', meta)
                for p in proc.values():
                    print(json.dumps(name), file=p.stdin, flush=True)
                wait(proc, [folder/(k+'.done') for k in proc]+[folder/'decision.json'], time.monotonic()+240)
                decision = json.loads((folder/'decision.json').read_bytes())
                if any(json.loads((folder/(k+'.done')).read_bytes())['frame'] != frame for k in proc) or decision['frame'] != frame:
                    raise RuntimeError('worker generation mismatch')
            receipt = writer.send(n, decision, frame)
            snap, new, state = observe(receipt['next_frame'])
            clips.append(snap)
            video.write(past['arr_0'][:, :, :3].copy())
            print(json.dumps(dict(id=args.case, scope='steady', manifest=manifest, decision=decision, health=health, input=meta,
                                  speed=float(np.linalg.norm(snap['hist'][-1, 3:5])), ax=snap['a'], gear=snap['gear'],
                                  contacts=contacts[:], **receipt), allow_nan=False), file=f, flush=True)
            if contacts:
                raise RuntimeError('collision')
            meta, health = new, state
    except Exception as exc:
        publish(args.out/'halt.json', dict(cause=repr(exc), log=writer.halt(repr(exc))))
        raise
    elapsed = (time.monotonic_ns()-started)/1e9
    publish(args.out/'prefix.json', dict(id=args.case, ticks=args.ticks, wall_s=elapsed, rtf=args.ticks*.05/elapsed, scope='steady'))
