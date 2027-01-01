"""Trains the correction layer. All arms share data, loss, steps and first weights. Only inputs or data source differ.

V1 V2 V3 S0  inputs (see correction.OPEN), plain imitation       E0 = V3
E1           V3 inputs, disturbed copies replace half of a batch
E2           V3 inputs, three rounds on the states the student reached itself
E3           both
"""
import numpy as np
import torch

from correction import BLOCKS, Layer, bend_plan

ARMS = dict(V1='V1', V2='V2', V3='V3', S0='S0', E0='V3', E1='V3', E2='V3', E3='V3')
BATCH, STEPS, SEEDS = 32, 600, (307, 431, 719)    # 2000 overfitted, see ON_KAYIT.md
TRAIN, CHECK = 'Town12', 'Town15'


def budget(arm):
    """Steps per round. The sum is the same for every arm."""
    return [STEPS*2//5]+[STEPS//5]*3 if arm in ('E2', 'E3') else [STEPS]


def refuse(towns):
    if set(towns) != {TRAIN}:
        raise ValueError(('forbidden training map', towns))


def loss_of(layer, x, path, want):
    return torch.nn.functional.smooth_l1_loss(bend_plan(path, layer(x))[:, :, :2], want[:, :, :2])


def noisy(x, visual, rng):
    """Dimmer or blurred features, small errors of the measured motion and lane. Words and label stay."""
    x, visual = x.copy(), visual.copy()
    spread = visual.std(0, keepdims=True)
    visual = visual*rng.uniform(.8, 1.2, (len(x), 1))+rng.normal(size=visual.shape)*spread*.15
    for name, much in (('motion', .03), ('lane', .03)):
        x[:, BLOCKS[name]] += rng.normal(size=x[:, BLOCKS[name]].shape)*much
    return x.astype(np.float32), visual.astype(np.float32)


def fit(data, arm, seed, steps, layer=None, watch=None, augment=None):
    """Trains on `data`, continuing `layer` if given. Scales and image directions come from the first round only."""
    augment = arm in ('E1', 'E3') if augment is None else augment
    rng = np.random.default_rng([seed, 1+int(data['round'].max())])
    if layer is None:
        layer = Layer(seed, ARMS[arm])
        v = torch.from_numpy(data['visual'])
        layer.centre.copy_(v.mean(0))
        _, _, axes = torch.linalg.svd(v-layer.centre, full_matrices=False)
        k = min(len(axes), layer.basis.shape[1])
        layer.basis.zero_()
        layer.basis[:, :k] = axes[:k].T
        x = with_view(layer, data['x'], data['visual'])
        layer.mean.copy_(x.mean(0))
        layer.scale.copy_(x.std(0).clamp(min=.05))
    last = np.flatnonzero(data['round'] == data['round'].max())
    rest = np.flatnonzero(data['round'] < data['round'].max())
    move, log = torch.optim.AdamW(layer.parameters(), lr=1e-3), []
    for _ in range(steps):
        pick = rng.choice(last, BATCH) if not len(rest) else np.r_[rng.choice(last, BATCH//2), rng.choice(rest, BATCH-BATCH//2)]
        if watch:
            watch(pick)
        x, visual = data['x'][pick], data['visual'][pick]
        if augment:
            half = BATCH//2
            order = rng.permutation(BATCH)[:half]
            x, visual = x.copy(), visual.copy()
            x[order], visual[order] = noisy(x[order], visual[order], rng)
        loss = loss_of(layer, with_view(layer, x, visual), torch.from_numpy(data['path'][pick]), torch.from_numpy(data['want'][pick]))
        move.zero_grad()
        loss.backward()
        move.step()
        log.append(float(loss.detach()))
    return layer.eval(), log or [float('nan')]


def with_view(layer, x, visual):
    x = torch.from_numpy(x).clone()
    x[:, BLOCKS['visual']] = layer.view(visual)
    return x


@torch.inference_mode()
def score(layer, data):
    """Mean distance to the teacher before and after the correction, in metres."""
    x, path, want = with_view(layer, data['x'], data['visual']), torch.from_numpy(data['path']), torch.from_numpy(data['want'])
    d = lambda p: (p[:, :, :2]-want[:, :, :2]).norm(dim=-1).mean(1)
    return d(path).numpy(), d(bend_plan(path, layer(x))).numpy()
