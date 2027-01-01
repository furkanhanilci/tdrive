"""A plan is used when it is .8 to 2 s old. What the follower will check then must hold when the plan is chosen.

The choice looked at 2 s only. Plans that left the lane after that stopped a well centred car from 50 km/h.
"""
from pathlib import Path

import numpy as np
import pytest

from mapfree import SELECTION_KNOTS, admissible
from vcu import project_path

ROAD = np.c_[np.arange(-2., 81.), np.zeros(83)]
X = 13.*.5*np.arange(1, 9)
# Recorded at 50 km/h, metres from the lane centre at .5 s steps. Each one stopped the car.
STOPPED = [[-.38, -.40, -.53, -.96, -1.79, -2.82, -3.79, -4.59],
           [.02, .10, .00, -.36, -.92, -1.46, -2.28, -3.49],
           [-.10, -.33, -.55, -.90, -1.53, -2.25, -3.44, -4.53]]


def path(y):
    return np.c_[X, y, np.zeros(8)]


@pytest.mark.parametrize('y', STOPPED)
def test_a_plan_whose_tail_leaves_the_lane_is_not_offered(y):
    assert admissible(path(y), ROAD, 13.)
    assert not admissible(path(y), ROAD, 13., SELECTION_KNOTS)


def test_an_offered_plan_passes_the_follower_for_as_long_as_it_is_used():
    rng, used = np.random.default_rng(3), 0
    for _ in range(3000):
        p = path(np.cumsum(rng.normal(0, .35, 8)))
        if not admissible(p, ROAD, 13., SELECTION_KNOTS):
            continue
        used += 1
        for age in np.arange(0., 2.01, .1):                 # the car follows the plan, 2 s is 40 frames
            t = np.arange(9)*.5
            x, y = np.interp(age, t, np.r_[0., p[:, 0]]), np.interp(age, t, np.r_[0., p[:, 1]])
            left, _ = project_path(p, (0., 0., 0.), (x, y, 0.), age)
            assert admissible(left, ROAD-[x, y], 13.)
    assert used > 300


def test_the_choice_uses_the_longer_check_and_the_follower_keeps_its_own():
    root = Path(__file__).parents[1]/'scripts'
    assert 'admissible(p,road,speed,SELECTION_KNOTS)' in (root/'continuous_policy.py').read_text()
    assert 'admissible(p,road,v)' in (root/'trajectory_tracker.py').read_text()
