"""Radar looks for a stopped obstacle along the lane the camera measured, not straight ahead (D-040).

Straight ahead, a guard rail beyond a bend was an obstacle and a car stopped inside the bend was not.
"""
import json

import numpy as np

from test_safety_continuity import lane_image, straight_plan, tick
from vision import Tracker

X = np.arange(-2., 81.)
BEND = np.c_[X, .003*X**2]                                  # 4.8 m to the right at 40 m
V = 13.


def returns(x, y, n=8):
    """Static points as radar_points gives them: x, y, radial speed."""
    return np.c_[np.full(n, x)+np.linspace(0, .5, n), np.full(n, y)+np.linspace(-.4, .4, n), np.full(n, -V)]


def seen(radar, road):
    t = Tracker()
    t.step(1, (0., 0., 0.), V, [], radar, road=road)
    return t.predict(1, (0., 0., 0.))


def test_a_guard_rail_beyond_the_bend_is_no_obstacle():
    assert seen(returns(40., 0.), BEND) == []


def test_a_car_stopped_inside_the_bend_is_found():
    got = seen(returns(40., 4.8), BEND)
    assert len(got) == 1 and abs(got[0]['x']-40.) < 1. and abs(got[0]['y']-4.8) < .5 and abs(got[0]['vx']) < .5


def test_without_a_measured_lane_the_search_stays_straight():
    assert len(seen(returns(40., 0.), None)) == 1 and seen(returns(40., 4.8), None) == []


def raw(x, y, n=8):
    """The same points as the sensor sends them, .8 m above the ground and 2.4 m ahead of the pose."""
    p = returns(x, y, n)
    r, h = np.hypot(p[:, 0]-2.4, p[:, 1]), np.arctan2(p[:, 1], p[:, 0]-2.4)
    return np.c_[p[:, 2], h, np.zeros(n), r].astype(np.float32)


def bend_image(marked=True):
    """Front view of both borders of a lane that bends like BEND."""
    from mapfree import F
    im = np.full((540, 960, 4), 60, np.uint8)
    for row in range(283, 540) if marked else ():
        x = F*1.6/(row-270)+.8
        for side in (-1.78, 1.78):
            u, half = 480+F*(.003*x*x+side)/(x-.8), max(1., .06*F/(x-.8))
            im[row, max(0, int(u-half)):max(0, int(u+half)+1), :3] = 230
    return im


def captured(folder, monkeypatch, radar, marked=True):
    """Tracks of the keyframe perception with no camera box at all."""
    from evidence import from_capture
    folder.mkdir()
    for age in (30, 20, 10, 0):
        x = -age*.05*V
        np.savez(folder/f'scene_occluded_ped_{age}.npz', frame=100-age, arr_0=bend_image(marked), radar=radar.ravel(),
                 hist=np.array([[x if age else 0., 0., 0., V, 0., 0., 0.]]), command=np.array([0., 1., 0., 0.]))
    (folder/'input.json').write_text(json.dumps(dict(frame=100, navigation=dict(
        frame=100, forward_m=40., right_m=4.8, maneuver='straight'))))
    monkeypatch.setenv('ASTRA_INPUT_DIR', str(folder))
    none = lambda *a: []
    return from_capture(none, none, lambda *a: np.zeros((0, 1, 1), bool), navigation=True)[1]


def test_the_keyframe_perception_searches_along_the_lane(tmp_path, monkeypatch):
    assert captured(tmp_path/'rail', monkeypatch, raw(40., 0.)) == []
    assert len(captured(tmp_path/'car', monkeypatch, raw(40., 4.8))) == 1


def test_the_keyframe_perception_stays_straight_without_a_lane(tmp_path, monkeypatch):
    assert len(captured(tmp_path/'rail', monkeypatch, raw(40., 0.), marked=False)) == 1


def test_the_follower_brakes_for_a_car_stopped_inside_the_bend(tmp_path):
    from trajectory_tracker import Follow
    f, out = Follow(), []
    for i in range(3):
        folder = tick(tmp_path/str(i), 10+i, 13., straight_plan(10, 13.))
        bend_image().tofile(folder/'front.bgra')
        raw(20., 1.9).tofile(folder/'radar.f32')
        m = json.loads((folder/'input.json').read_text())
        m['navigation'].update(right_m=4.8)
        (folder/'input.json').write_text(json.dumps(m))
        out.append(f.decide(folder))
    assert out[-1]['emergency'] and out[-1]['brake_reason'] == 'threat'
