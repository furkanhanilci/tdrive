"""The small trained layer: what it may change, what it may see, and its teacher."""
import numpy as np
import pytest
import torch

from correction import OUT, BLOCKS, LIMITS, Layer, arm_mask, bend_plan, size
from teacher import expert

T = .5*np.arange(1, 9)


def straight(v):
    return np.c_[v*T, np.zeros(8), np.zeros(8)]


def bend(p, push, near, far, turn=(0.,)*5):
    return bend_plan(torch.tensor(np.asarray(p)[None], dtype=torch.float32), torch.tensor([[push, near, far, *turn]], dtype=torch.float32))[0].numpy()


def test_no_correction_returns_the_frozen_plan():
    curve = np.c_[8*T, .05*(8*T)**2/8, np.arctan(.1*8*T/8)]
    assert bend(curve, 0., 0., 0.)[:, :2] == pytest.approx(curve[:, :2], abs=1e-4)


def test_the_layer_can_stop_the_car_and_start_it():
    assert bend(straight(8.), -1., 0., 0.)[:, :2] == pytest.approx(0., abs=1e-4)
    started = bend(np.zeros((8, 3)), 1., 0., 0.)
    assert started[-1, 0] == pytest.approx(.5*LIMITS['push']*16, abs=1e-3) and (np.diff(started[:, 0]) > 0).all()


def test_the_layer_can_turn_a_straight_plan_through_a_junction():
    """Every arm needs this: the locked routes hold 111 turns and the sideways shift alone ends at 1.5 m."""
    angle = np.arange(0, np.pi/2, .1)
    for sign in (-1, 1):
        line = np.r_[np.c_[np.arange(0, 60, 2.), np.zeros(30)], np.c_[60+12*np.sin(angle), sign*12*(1-np.cos(angle))],
                     np.c_[np.full(30, 72.), sign*np.arange(14, 74, 2.)]]
        for x in (46., 52., 58.):
            want = torch.tensor(expert(dict(x=x, y=0., yaw=0., kmh=22., actors=[], light=None), line, None, 50, x)[None], dtype=torch.float32)
            plan = torch.tensor(straight(6.1)[None], dtype=torch.float32)
            out = torch.zeros(1, OUT, requires_grad=True)
            move = torch.optim.Adam([out], lr=.05)
            for _ in range(600):
                move.zero_grad()
                miss = (bend_plan(plan, out)[:, :, :2]-want[:, :, :2]).norm(dim=-1)
                miss.pow(2).mean().backward()
                move.step()
            assert miss.max() < .5, (sign, x, miss)


def test_a_turn_is_bounded_and_keeps_its_length():
    p = bend(straight(8.), 0., 0., 0., (99.,)*5)
    step = np.hypot(*np.diff(np.r_[[[0., 0.]], p[:, :2]], axis=0).T)
    assert step.max() <= 4.01 and np.abs(np.diff(np.unwrap(p[:, 2]))).max() <= 4*LIMITS['curve']+1e-3
    left = bend(straight(8.), 0., 0., 0., (-1.,)*5)
    assert left[-1, 1] < -3 and left[-1, 2] < -.3


def test_the_side_shift_is_bounded():
    far = bend(straight(8.), 0., 9., 9.)
    assert abs(far[:, 1]).max() <= LIMITS['side']+1e-5 and far[0, 1] < far[-1, 1]


def test_a_fresh_layer_changes_nothing():
    layer = Layer(0)
    x = torch.randn(5, size())
    assert torch.equal(layer(x), torch.zeros(5, OUT))


def test_closed_blocks_cannot_reach_the_output():
    """An arm without a block is blind to it from the first step on."""
    layer = Layer(0)
    torch.nn.init.normal_(layer.net[-1].weight)
    x = torch.randn(4, size())
    for arm, closed in (('V1', ('text', 'lane')), ('V2', ('lane',)), ('S0', ('visual',)), ('V3', ())):
        layer.mask.copy_(arm_mask(arm))
        y, before = x.clone(), layer(x)
        for name in closed:
            y[:, BLOCKS[name]] += 5.
        assert torch.equal(layer(y), before), arm
        y[:, BLOCKS['path']] += 5.
        assert not torch.equal(layer(y), before)


LINE = np.c_[np.arange(0., 300., 5.), np.zeros(60)]


def state(v=8., y=0., yaw=0., actors=(), light=None):
    return dict(x=50., y=y, yaw=yaw, kmh=3.6*v, actors=list(actors), light=light)


def car(x, y=0., v=0.):
    return [9, 'vehicle', x, y, 0., v, 0., 2.4, 1.]


def test_the_teacher_keeps_speed_on_a_free_road():
    p = expert(state(50/3.6), LINE, None, 50.)
    assert p[-1, 0] == pytest.approx(4*50/3.6, rel=.03) and abs(p[:, 1]).max() < 1e-6


def test_the_teacher_stops_behind_a_standing_car_and_passes_one_beside_the_lane():
    p = expert(state(8., actors=[car(75.)]), LINE, None, 50.)
    assert p[-1, 0] < 25-2.4-2.4-1. and p[-1, 0]-p[-2, 0] < 2.5
    assert expert(state(8., actors=[car(75., 3.5)]), LINE, None, 50.)[-1, 0] > 32.


def test_the_teacher_stops_at_a_red_light_before_the_junction():
    junction = np.zeros(60, bool)
    junction[14:18] = True                                  # 70 m along the route, 20 m ahead
    p = expert(state(8., light='Red'), LINE, junction, 50.)
    assert p[-1, 0] < 20-2.4
    assert expert(state(8., light='Green'), LINE, junction, 50.)[-1, 0] > 32.


def test_the_teacher_returns_to_the_lane_and_slows_in_a_bend():
    p = expert(state(8., y=1.), LINE, None, 50.)
    assert p[0, 1] > -.4 and p[-1, 1] == pytest.approx(-1., abs=.05)
    a = np.arange(0., 3.2, .2)
    ring = np.vstack((LINE[:11], np.c_[50+25*np.sin(a), 25-25*np.cos(a)][1:]))
    assert expert(state(12.), ring, None, 50.)[-1, :2].max() < 40. and expert(state(12.), ring, None, 50.)[-1, 1] > 10.


def test_a_saved_layer_drives_like_the_trained_one(tmp_path):
    from correction import load, save
    layer = Layer(3, 'V2')
    torch.nn.init.normal_(layer.net[-1].weight)
    layer.mean += .3
    layer.basis.normal_()
    save(layer, tmp_path/'a.pt', dict(note='x'))
    again, info = load(tmp_path/'a.pt')
    x = torch.randn(3, size())
    assert torch.equal(layer(x), again(x)) and torch.equal(layer.view(torch.ones(256)), again.view(torch.ones(256)))
    assert info['arm'] == 'V2' and info['seed'] == 3 and info['note'] == 'x'
