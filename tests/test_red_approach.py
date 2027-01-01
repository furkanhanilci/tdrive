"""M14-B follows the M11 path slowly enough to stop in comfort at a held red. The path itself is not touched (D-034)."""
import json

import numpy as np
import pytest

from test_safety_continuity import straight_plan, tick


def brake_limit(v):
    """The emergency limit of the follower, unchanged."""
    return max(.8, .25*v+v*v/11.+.65)


def test_the_car_rolls_to_rest_before_the_stop_without_the_emergency_brake():
    from longitudinal import Longitudinal
    lon, v, a, d = Longitudinal(), 50/3.6, 0., 60.
    for _ in range(600):
        assert d > brake_limit(v)
        x = 50/3.6*np.arange(1, 9)*.5                       # M11 keeps asking for 50 km/h
        a, _ = lon.track(np.c_[x, np.zeros((8, 2))], v, a, d, 0., limit=50/3.6, stop=d)
        assert a > -4.
        d -= max(0., v*.05+a*.00125)
        v = max(0., v+a*.05)
    assert v < .1 and .8 < d < 2.


def request(folder, v, lamp, plan=13.):
    from trajectory_tracker import Follow
    folder = tick(folder, 10, v, straight_plan(10, plan))
    m = json.loads((folder/'input.json').read_text())
    m['plan']['lamp'] = lamp
    (folder/'input.json').write_text(json.dumps(m))
    return Follow().decide(folder)


def test_the_follower_slows_for_a_red_far_ahead_and_keeps_the_path(tmp_path):
    red = request(tmp_path/'red', 10., dict(seen=True, label='red', z=44.))      # stop 20 m ahead
    free = request(tmp_path/'free', 10., dict(seen=False, label='unknown', z=None))
    assert not red['emergency'] and 'fallback' not in red
    assert red['vcu']['speed'] < 10. < free['vcu']['speed']
    assert red['reference'] == free['reference'] and red['vcu']['steer'] == pytest.approx(free['vcu']['steer'])


def test_a_path_that_is_slow_enough_already_is_followed_unchanged(tmp_path):
    red = request(tmp_path/'red', 5., dict(seen=True, label='red', z=90.), 5.)
    free = request(tmp_path/'free', 5., dict(seen=False, label='unknown', z=None), 5.)
    assert red['vcu'] == free['vcu']


def test_a_red_seen_too_late_still_gets_the_emergency_brake(tmp_path):
    red = request(tmp_path/'red', 12., dict(seen=True, label='red', z=36.))      # stop 12 m ahead
    assert red['emergency'] and red['brake_reason'] == 'threat' and red['cmd'][2] == .95
