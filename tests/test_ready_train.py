"""Disturbed copies and batches of the learning arms of the ready model."""
import math

import numpy as np
import pytest

from ready_train import FOV, batches, turned, turned_goals, turned_state


def pixel(p, w=1024, h=512):
    f = w/2/math.tan(math.radians(FOV)/2)
    return int(round(w/2+f*p[1]/p[0])), h//2


def test_picture_and_goal_turn_together():
    goal = (30., 2.)
    im = np.zeros((512, 1024, 3), np.uint8)
    x, y = pixel(goal)
    im[y-3:y+4, x-3:x+4] = 255
    for deg in (-5., 5.):
        new = turned(im, deg)
        x2, y2 = pixel(turned_goals([goal], deg)[0])
        assert new[y2, x2].min() > 200 and new[y, x].max() < 50, deg


def test_the_turned_car_is_told_to_come_back():
    from ready_learn import labels
    s = dict(x=50., y=0., yaw=0., kmh=36., light=None, actors=[])
    path, _ = labels(turned_state(s, 5.), [(5.*i, 0.) for i in range(60)], None, 50, 50.)
    assert path[-1, 1] < -1.2 and s['yaw'] == 0.


def test_later_rounds_take_half_from_the_newest_drives():
    b = batches([list('aaaaaaaa'), list('bbbb'), list('cccc')], steps=50, size=8, seed=1, disturbed=False)
    assert len(b) == 50 and all(sum(g == 2 for g, _, _ in x) == 4 for x in b)
    assert {g for x in b for g, _, _ in x} == {0, 1, 2} and not any(d for x in b for _, _, d in x)


def test_disturbed_copies_replace_half_and_add_nothing():
    b = batches([list(range(40))], steps=30, size=8, seed=1, disturbed=True)
    assert all(len(x) == 8 and sum(d for _, _, d in x) == 4 for x in b)
    assert b == batches([list(range(40))], steps=30, size=8, seed=1, disturbed=True)
    with pytest.raises(ValueError):
        batches([[1], []], steps=1, size=8, seed=1, disturbed=False)
