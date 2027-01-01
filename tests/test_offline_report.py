"""The offline judge: distances, contacts, lane keeping and equal candidate budgets on scenes with a known answer."""
import numpy as np
import pytest

from offline_report import best_of, collides, displacement, future, intervals, leaves_lane

T = .5*np.arange(1, 9)


def straight(v, y=0.):
    return np.c_[v*T, np.full(8, y), np.zeros(8)]


def actor(x, y, h=0., v=0.):
    """Nine truth rows of one car in world axes: id, x, y, heading, z, vx, vy and half sizes."""
    return np.array([[7, x+v*t, y, h, 0., v, 0., 2.4, 1., .8] for t in np.r_[0., T]])


def test_the_expert_future_is_seen_from_the_car():
    # Heading along world +y. Its right side is world -x.
    ego = np.array([[1, 5., 2.+10*t, np.pi/2, 0, 0, 10., 2.46, .92, .7] for t in np.r_[0., T]])
    assert future(ego)[:, :2] == pytest.approx(straight(10.)[:, :2], abs=1e-9)
    ego[:, 1] -= np.r_[0., T]
    assert (future(ego)[:, 1] > 0).all()


def test_displacement_is_the_mean_and_the_last_distance():
    ade, fde = displacement(straight(11.), straight(10.))
    assert ade == pytest.approx(T.mean()) and fde == pytest.approx(4.)


def test_contact_counts_at_the_same_time_only():
    me = [0., 0., 0., 2.46, .92]
    assert collides(straight(10.), me, [actor(30., 0.)])
    assert not collides(straight(10.), me, [actor(30., 3.)])
    assert not collides(straight(10.), me, [actor(10., 0., v=10.)])      # a lead at the same speed
    assert not collides(straight(5.), me, [actor(30., 0.)])              # stops short of it in this horizon


def test_who_already_touches_the_car_is_no_new_contact():
    assert not collides(straight(10.), [0., 0., 0., 2.46, .92], [actor(1., 0., v=0.)])


def test_leaving_the_lane_is_more_than_a_metre_from_its_centre():
    lane = np.c_[np.arange(0., 70.), np.zeros(70)]
    assert not leaves_lane(straight(10., .9), lane) and leaves_lane(straight(10., 1.1), lane)


def test_an_equal_budget_gives_the_larger_family_no_advantage():
    """Three families of the same quality. All eighteen beat six, six of the eighteen do not."""
    rng = np.random.default_rng(0)
    cost = rng.uniform(1, 2, (4000, 18))
    one = np.mean([best_of(c, range(6), 6) for c in cost])
    three = np.mean([best_of(c, range(18), 6) for c in cost])
    assert np.mean([best_of(c, range(18), 18) for c in cost]) < one-.05 and abs(three-one) < .01


def test_the_interval_resamples_whole_drives():
    """Ten copies of a scene are one observation."""
    values, groups = np.repeat([0., 1., 2., 3.], 10), np.repeat(np.arange(4), 10)
    low, high = intervals(values, groups)
    alone = intervals(values[::10], groups[::10])
    assert low == pytest.approx(alone[0], abs=.1) and high == pytest.approx(alone[1], abs=.1)
