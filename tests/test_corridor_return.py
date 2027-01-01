"""The 1 m corridor limit stays. Only a slow car already outside it may follow a plan that leads straight back."""
from pathlib import Path
import numpy as np
import pytest

from mapfree import admissible

X = np.arange(-2., 81.)


def road(offset):
    return np.c_[X, np.full(len(X), float(offset))]


def path(y, x=None):
    x = np.arange(1, 9)*1.5 if x is None else np.asarray(x, float)
    return np.c_[x, y, np.zeros(8)]


BACK = [.02, .1, .25, .45, .7, .95, 1.1, 1.15]


@pytest.mark.parametrize('side', [-1, 1])
def test_a_slow_car_outside_may_return(side):
    assert admissible(path(side*np.array(BACK)), road(side*1.2), 0.)
    assert admissible(path(side*np.array(BACK)), road(side*1.2), 2.7)


def test_speed_ends_the_exception():
    assert not admissible(path(BACK), road(1.2), 2.8)


def test_inside_the_limit_nothing_changes():
    rng = np.random.default_rng(1)
    for _ in range(2000):
        offset, v = rng.uniform(-.999, .999), rng.uniform(0, 14)
        p = path(np.cumsum(rng.normal(0, .35, 8)))
        old = np.abs(p[:4, 1]-offset).max() < 1.
        assert admissible(p, road(offset), v) == old


@pytest.mark.parametrize('y', [
    np.zeros(8),                                      # stays outside
    -np.array(BACK),                                  # leaves further
    [-.05, .1, .3, .5, .7, .9, 1.1, 1.2],             # first away, then back
    [.02, .05, .08, .1, .12, .14, .15, .16],          # closer, but never inside
    [.3, .25, .5, .7, .9, 1., 1.1, 1.2],              # turns away again on the way
    [1.1, 2.4, 2.5, 2.5, 2.5, 2.5, 2.5, 2.5],         # crosses the lane and leaves on the other side
])
def test_other_plans_outside_stay_rejected(y):
    assert not admissible(path(y), road(1.3), 0.)


def test_a_standing_plan_is_no_return():
    assert not admissible(path(np.zeros(8), np.zeros(8)), road(1.1), 0.)


def test_points_already_passed_do_not_count_as_progress():
    x = [-1., -.5, .5, 2., 4., 6., 8., 10.]
    assert admissible(path([0, 0, .02, .1, .3, .6, .9, 1.1], x), road(1.2), 1.)
    assert not admissible(path([.5, .4, 0, 0, 0, 0, 0, 0], x), road(1.2), 1.)


def test_both_loops_use_the_one_definition():
    root = Path(__file__).parents[1]/'scripts'
    for name in ('continuous_policy.py', 'trajectory_tracker.py'):
        assert 'admissible(' in (root/name).read_text()
