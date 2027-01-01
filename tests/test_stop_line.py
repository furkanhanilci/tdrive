"""The stop position at a red lamp comes from the painted line, not only from a fixed 24 m before the lamp (D-034)."""
import numpy as np
import pytest

from heads import LampTracker
from mapfree import F
from test_safety_continuity import lane_image, straight_plan, tick

ROAD = np.c_[np.arange(-2., 34.), np.zeros(36)]
FRONT = 2.46


def with_line(x, half=1.75):
    """The lane picture with a .4 m wide stop line, its centre x metres ahead of the car."""
    im = lane_image()
    row = lambda d: int(round(270+F*1.6/(d-.8)))
    for r in range(row(x+.2), row(x-.2)+1):
        d = F*1.6/(r-270)
        im[r, int(480-half*F/d):int(480+half*F/d), :3] = 225
    return im


def approach(lamp, start, until, v=5., picture=with_line):
    """Drive at v from `start` to `until` metres before the line."""
    for d in np.arange(start, until, -v*.05):
        lamp.step(picture(d), ROAD, v, dt=.05)
    return d


def far_lamp():
    """Red lamp 50 m ahead while the line is 14 m ahead, as at the junction the car ran through."""
    lamp = LampTracker()
    lamp.confirm(dict(seen=True, label='red', z=50.), 0., 5.)
    return lamp


def test_a_painted_line_moves_the_stop_in_front_of_it():
    lamp = far_lamp()
    d = approach(lamp, 14., 8.)
    assert lamp.distance > d                                # the fixed offset alone would stop beyond the line
    assert 0. < lamp.target <= d-FRONT                      # the front bumper stays before the line


def test_without_a_line_the_lamp_estimate_is_kept():
    lamp = far_lamp()
    approach(lamp, 14., 8., picture=lambda d: lane_image())
    assert lamp.target == pytest.approx(lamp.distance)


def test_a_line_alone_never_stops_the_car():
    lamp = LampTracker()
    approach(lamp, 14., 8.)
    assert lamp.distance is None and lamp.target is None


def test_a_mark_that_does_not_span_the_lane_is_no_stop_line():
    lamp = far_lamp()
    approach(lamp, 14., 8., picture=lambda d: with_line(d, half=.5))
    assert lamp.target == pytest.approx(lamp.distance)


def test_one_picture_is_not_enough():
    lamp = far_lamp()
    for _ in range(10):
        lamp.step(with_line(12.), ROAD, 0., dt=.05)         # standing still is one view, however often it is read
    assert lamp.target == pytest.approx(lamp.distance)


def test_the_line_is_carried_on_when_it_leaves_the_picture_and_dropped_once_crossed():
    lamp = far_lamp()
    d = approach(lamp, 14., 6.)
    before = lamp.target
    lamp.step(lane_image(), ROAD, 20., dt=.1)               # 2 m with the line hidden
    assert lamp.target == pytest.approx(max(0., before-2.), abs=.05)
    lamp.step(lane_image(), ROAD, 20., dt=1.)
    assert lamp.target == pytest.approx(lamp.distance)


def test_green_releases_the_stop_at_the_line():
    lamp = far_lamp()
    approach(lamp, 14., 8.)
    lamp.confirm(dict(seen=True, label='green', z=40.), 0., 5.)
    assert lamp.target is None


def test_the_follower_brakes_for_the_line_it_sees(tmp_path):
    """Lamp 50 m ahead at 8 m/s: the fixed offset puts the stop 26 m away, the line is 9 m away."""
    import json
    from trajectory_tracker import Follow
    f, out = Follow(), []
    for i in range(12):
        folder = tick(tmp_path/str(i), 10+i, 8., straight_plan(10, 8.))
        m = json.loads((folder/'input.json').read_text())
        m['plan']['lamp'] = dict(seen=True, label='red', z=50.)
        (folder/'input.json').write_text(json.dumps(m))
        with_line(13.4-.4*i).tofile(folder/'front.bgra')
        out.append(f.decide(folder))
    assert not out[0]['emergency'] and out[-1]['emergency'] and out[-1]['brake_reason'] == 'threat'
