"""Training arms: same budget, same start, no forbidden map, later rounds keep the earlier data."""
import numpy as np
import pytest
import torch

from correction import BLOCKS, size
from train import ARMS, BATCH, budget, fit, noisy, refuse


def data(n=200, seed=0):
    """The right answer is to stop whenever the first lane number is high."""
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, size())).astype(np.float32)
    path = np.zeros((n, 8, 3), np.float32)
    path[:, :, 0] = 4*np.arange(1, 9)
    want = path.copy()
    stop = x[:, BLOCKS['lane'].start] > 0
    want[stop] = 0.
    return dict(x=x, visual=rng.normal(size=(n, 256)).astype(np.float32), path=path, want=want, round=np.zeros(n, int),
                group=np.array([f'g{i//20}' for i in range(n)]))


def test_every_arm_gets_the_same_number_of_steps():
    assert {sum(budget(a)) for a in ARMS} == {sum(budget('E0'))} and len(budget('E0')) == 1 and len(budget('E2')) == 4


def test_training_learns_what_its_arm_can_see():
    d = data()
    loss = {}
    for arm in ('V3', 'V2'):
        layer, log = fit(d, arm, 307, 400)
        loss[arm] = log[-1]
    assert loss['V3'] < .5*loss['V2']


def test_same_seed_same_weights_and_arms_share_their_start():
    d = data()
    a, b = (fit(d, 'V3', 307, 5)[0] for _ in range(2))
    assert all(torch.equal(p, q) for p, q in zip(a.parameters(), b.parameters()))
    c = fit(d, 'V1', 307, 0)[0]
    e = fit(d, 'V3', 307, 0)[0]
    assert all(torch.equal(p, q) for p, q in zip(c.parameters(), e.parameters()))


def test_half_of_a_later_batch_comes_from_the_last_round():
    d = data()
    d['round'][150:] = 1
    seen = []
    fit(d, 'V3', 307, 3, watch=seen.append)
    assert all((d['round'][i] == 1).sum() == BATCH//2 for i in seen)


def test_noise_keeps_the_label_and_the_words():
    d = data()
    x, v = noisy(d['x'][:32], d['visual'][:32], np.random.default_rng(1))
    assert (x[:, BLOCKS['text']] == d['x'][:32, BLOCKS['text']]).all() and not (x == d['x'][:32]).all() and not (v == d['visual'][:32]).all()


def test_only_the_training_town_may_enter():
    refuse(['Town12'])
    for t in ('Town15', 'Town01', 'Town05', 'Town06'):
        with pytest.raises(ValueError):
            refuse(['Town12', t])


def test_a_teacher_beyond_the_limit_does_not_blow_the_layer_up():
    """Half of the labels are faster than any correction allows. The other half still has to be learnt."""
    from correction import bend_plan, size
    from train import fit, with_view
    rng, n = np.random.default_rng(5), 200
    path = np.zeros((n, 8, 3), np.float32)
    path[:, :, 0] = 2*np.arange(1, 9)
    want, x = path.copy(), rng.normal(size=(n, size())).astype(np.float32)
    far = x[:, 24] > 0
    want[far, :, 0] *= 4
    want[~far, :, 0] *= .5
    data = dict(x=x, visual=rng.normal(size=(n, 256)).astype(np.float32), path=path, want=want, round=np.zeros(n, int), group=np.zeros(n, int))
    layer, log = fit(data, 'V3', 307, 1500)
    out = layer(with_view(layer, x, data['visual'])).detach()
    assert out[:, 0].abs().max() < 10, float(out[:, 0].abs().max())
    near = (bend_plan(torch.from_numpy(path), out)[~far][:, :, 0]-torch.from_numpy(want[~far][:, :, 0])).abs().mean()
    assert near < .5 and np.mean(log[-50:]) <= min(np.mean(log[i:i+50]) for i in range(0, 1450, 50))*1.1


def test_an_output_outside_the_limit_can_come_back():
    from correction import bound
    for start, goal, moves in ((3., 0., True), (3., 9., False), (-3., 0., True), (-3., -9., False), (.5, 0., True)):
        v = torch.tensor([start], requires_grad=True)
        ((bound(v)-goal)**2).sum().backward()
        assert bool(v.grad.abs().item() > 0) == moves, (start, goal)
    assert bound(torch.tensor([-3., .4, 3.])).tolist() == pytest.approx([-1., .4, 1.])
