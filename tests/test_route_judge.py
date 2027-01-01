"""The thesis judge on drives with a known answer."""
import numpy as np
import pytest

from route_judge import Progress, summary

LINE = np.c_[np.arange(0., 205., 5.), np.zeros(41)]


def test_progress_follows_the_route_and_never_falls():
    p = Progress(LINE)
    assert p.step(10., .5) == pytest.approx((10., .5))
    assert p.step(7., 0.)[0] == pytest.approx(10.)
    p.step(20., 0.)
    assert p.step(30., -1.)[0] == pytest.approx(30.)


def test_a_shortcut_to_a_later_part_is_not_progress():
    """The route comes back beside itself. Crossing over must not count the loop as driven."""
    out = np.c_[np.arange(0., 105., 5.), np.zeros(21)]
    back = np.c_[np.arange(100., -5., -5.), np.full(21, 8.)]
    p = Progress(np.vstack((out, back)))
    p.step(20., 0.)
    assert p.step(20., 8.)[0] < 30.


def rows(v, n=200, x0=0., contact=(), fallback=None):
    x = x0+np.cumsum(np.full(n, v*.05))
    return [dict(x=float(a), y=0., kmh=3.6*v, contacts=list(contact), interface='MRC' if fallback else 'NORMAL') for a in x]


def test_a_clean_finished_drive():
    s = summary(rows(10.), LINE, finish=90.)
    assert s['finished'] and s['success'] and s['contacts'] == 0 and s['metres'] == pytest.approx(99.5, abs=1)
    assert s['mean_kmh'] == pytest.approx(36.) and s['completion'] == 1.


def test_a_contact_or_leaving_the_lane_is_no_success():
    assert not summary(rows(10., contact=[5]), LINE, finish=90.)['success']
    off = rows(10.)
    for r in off[50:80]:
        r['y'] = 2.5
    s = summary(off, LINE, finish=90.)
    assert s['off_lane'] == pytest.approx(30/200) and not s['success']


def test_a_car_that_never_moves_is_a_failure_with_its_share_of_standing():
    s = summary(rows(0., fallback=True), LINE, finish=90.)
    assert not s['finished'] and s['standing'] == 1. and s['mrc'] == 1. and s['completion'] == 0.


def test_one_touch_over_many_ticks_is_one_contact():
    r = rows(10.)
    for i in range(50, 200):
        r[i]['contacts'] = list(range(50, min(i, 60)))
    for i in range(150, 200):
        r[i]['contacts'] = r[i]['contacts']+[150]
    assert summary(r, LINE, finish=90.)['contacts'] == 2


def test_the_path_given_to_the_expert_keeps_the_road_height():
    """Traffic manager looks for the nearest road point in 3D. At height 0 a hill road 322 m up becomes another road."""
    from types import SimpleNamespace as N
    from route_judge import path_points
    line = [N(transform=N(location=N(x=float(i), y=2., z=322.+i))) for i in range(3)]
    assert path_points(line) == [(1., 2., 323.), (2., 2., 324.)]
