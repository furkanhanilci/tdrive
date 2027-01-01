"""The driving policy on independent recorded scenes. Every scene gets a fresh episode, so none remembers another."""
import json
import sys
import time
import traceback
from pathlib import Path

import torch
from continuous_policy import Episode
from generation import publish

if __name__ == '__main__':
    torch.set_num_threads(1)
    for line in sys.stdin:
        folder = Path(json.loads(line))
        try:
            Episode().decide(folder)
            error = None
        except Exception as exc:
            traceback.print_exc()
            error = repr(exc)
            # The perception worker waits for the pools. Nothing more can be asked of it for this scene.
            if not (folder/'forecast.json').exists():
                publish(folder/'forecast.json', dict(frame=json.loads((folder/'input.json').read_text())['frame'], brk=True))
        publish(folder/'policy.done', dict(frame=folder.name, error=error, end_ns=time.monotonic_ns()))
