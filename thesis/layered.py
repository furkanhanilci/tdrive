"""Puts the trained layer behind the frozen planner. Screens and the follower see only the corrected plans."""
import os

import numpy as np
import torch

from correction import HEARD, bend_plan, load
from observations import build


def settle(plan, speed):
    """Plan of a standing car without points behind it. Such a point is jitter around "stay": the last point before it holds.

    The car has no reverse gear. Plans of a moving car, and plans that go back more than a metre, stay as they are and are refused.
    """
    low = np.minimum.accumulate(np.r_[0., plan[:, 0]][::-1])[::-1]
    if speed >= 1. or (np.maximum.accumulate(np.r_[0., plan[:, 0]])-low).max() > 1.:
        return plan
    out, last = plan.copy(), np.zeros(plan.shape[1])
    for i, point in enumerate(plan):
        last = out[i] = point if point[0] >= last[0] else last
    return out


class Layered:
    def __init__(self, layer=None, record=False):
        self.layer, self.record = layer, record

    @classmethod
    def from_env(cls):
        """THESIS_LAYER names the weights. THESIS_RECORD=1 keeps the slots for training, with or without a layer."""
        path, record = os.environ.get('THESIS_LAYER'), os.environ.get('THESIS_RECORD') == '1'
        layer = load(path)[0] if path else None
        if layer and os.environ.get('THESIS_COMMAND', 'common') != HEARD[layer.arm]:
            raise ValueError(('the planner of this arm must be told', HEARD[layer.arm]))
        return cls(layer, record) if path or record else None

    @torch.inference_mode()
    def correct(self, name, pools, said, **now):
        frozen = np.asarray(pools[name], float)
        basis = self.layer.view(said['visual']).numpy() if self.layer else np.zeros(32)
        x = np.stack([build(path=p, visual=basis, command=said['command'], comment=said['semantic_json'], **now) for p in frozen])
        extra = dict(slots=x[0].tolist(), visual=said['visual'], frozen=frozen[0].tolist()) if self.record else {}
        if self.layer is None:
            return pools, extra
        out = self.layer(torch.from_numpy(x))
        new = bend_plan(torch.from_numpy(frozen.astype(np.float32)), out).numpy().astype(float)
        new = np.stack([settle(p, now['speed']) for p in new])
        return {name: new.tolist()}, dict(extra, correction=out[0].tolist())
