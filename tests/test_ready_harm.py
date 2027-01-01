"""Robustness drives: night, blur, other wordings, the wrong turn."""
import json
from pathlib import Path

import numpy as np

from ready_campaign import plan, settings
from ready_extra import Late, Steady, blurred, opposite


def test_the_stage_pairs_every_harm_with_an_undisturbed_arm():
    s = [x for x in plan() if x['stage'] == 5]
    count = {a: sum(x['arm'] == a for x in s) for a in {x['arm'] for x in s}}
    assert count == dict(H0night=10, H1night=10, H0blur=10, H1blur=10, H0late5=10, H0late10=10, H0late20=10, Dsame=12, Dpara=12, Dwrong=12)
    assert settings(dict(arm='H1blur'), 0, 28940)['READY_COMMENT'] == '1' and settings(dict(arm='Dwrong'), 0, 28940)['READY_GOAL'] == 'command'


def test_motion_blur_smears_sideways_only():
    im = (np.random.default_rng(0).integers(0, 2, (512, 1024, 4))*255).astype(np.uint8)
    b = blurred(im)
    assert b.shape == im.shape and b.dtype == np.uint8 and abs(b.mean()-im.mean()) < 2 and b.std() < .3*im.std()
    line = np.zeros((64, 64, 4), np.uint8)
    line[32] = 255
    assert (blurred(line) == line).all()


def test_late_commands_come_a_fixed_number_of_steps_later():
    d = Late(3)
    assert [d.step(k) for k in range(6)] == [0, 0, 0, 0, 1, 2]


def test_the_wrong_command_swaps_left_and_right_only():
    assert opposite(['LANEFOLLOW', 'LEFT', 'RIGHT', 'STRAIGHT']) == ['LANEFOLLOW', 'RIGHT', 'LEFT', 'STRAIGHT']


def test_one_wording_per_route_and_command_not_a_new_one_every_step():
    a, b, options = Steady('r1'), Steady('r2'), [f's{i}' for i in range(8)]
    assert len({a.choice(options) for _ in range(20)}) == 1
    assert len({Steady(f'r{i}').choice(options) for i in range(40)}) > 4
