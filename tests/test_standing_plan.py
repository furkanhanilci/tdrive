"""A standing car has no way back: plan points that jitter behind it mean "stay"."""
import numpy as np

from layered import settle


def plan(*x):
    return np.array([[v, .1*i, .01*i] for i, v in enumerate(x)], float)


def test_jitter_behind_a_standing_car_means_stay_and_the_way_ahead_is_kept():
    p = plan(-.07, -.04, .05, .32, 1.6, 3.3, 5.3, 7.6)
    q = settle(p, 0.)
    assert np.diff(np.r_[0., q[:, 0]]).min() >= 0 and np.allclose(q[:2], 0) and np.array_equal(q[2:], p[2:])


def test_a_dip_on_the_way_holds_the_whole_point():
    q = settle(plan(.2, .5, .3, .4, .9, 2., 3., 4.), .5)
    assert np.allclose(q[2], q[1]) and np.allclose(q[3], q[1]) and q[4, 0] == .9


def test_a_moving_car_and_a_plan_that_really_reverses_are_left_for_the_check_to_refuse():
    p = plan(-.07, .5, 1., 2., 3., 4., 5., 6.)
    assert np.array_equal(settle(p, 3.), p)
    back = plan(-.5, -1., -1.5, -2., -2.5, -3., -3.5, -4.)
    assert np.array_equal(settle(back, 0.), back)
