"""Radar obstacle search under braking and beyond the part of the lane that is measured directly (D-040).

Braking dips the nose by .7 deg. The road 24 m ahead then lies .29 m above the wheels in body axes, over
the fixed ground threshold: braking itself produced an obstacle. Beyond 22 m the lane was only continued,
and a guard rail 45 m ahead fell into the continuation.
"""
import json

import numpy as np

from mapfree import F, Corridor, follow_borders
from test_radar_lane import V, raw
from test_safety_continuity import straight_plan, tick
from vision import Tracker, radar_points

DIP = np.tan(np.radians(.7))


def sent(x, y, h, v=-V):
    """Returns at body position x, y and height h, as the sensor sends them."""
    x, y, h = np.broadcast_arrays(np.asarray(x, float), y, h)
    flat = np.hypot(x-2.4, y)
    return np.c_[np.full(x.size, v), np.arctan2(y, x-2.4), np.arctan2(h-.8, flat),
                 np.hypot(flat, h-.8)].astype(np.float32)


def surface(slope):
    """The road itself, rising by `slope` in body axes."""
    x, y = np.meshgrid(np.arange(10., 45., 1.), np.linspace(-3., 3., 7))
    return sent(x.ravel(), y.ravel(), slope*x.ravel())


def car(x, slope, y=0.):
    h = np.linspace(.35, 1.3, 8)
    return sent(np.full(8, x), y, h+slope*x)


def found(radar):
    t = Tracker()
    t.step(1, (0., 0., 0.), V, [], radar_points(radar.tobytes()))
    return t.predict(1, (0., 0., 0.))


def test_the_road_is_no_obstacle_while_braking():
    assert found(surface(DIP)) == []


def test_a_car_is_found_at_its_own_distance_while_braking():
    got = found(np.vstack((surface(DIP), car(40., DIP))))
    assert len(got) == 1 and abs(got[0]['x']-40.) < 1.


def test_a_low_car_is_found_while_the_nose_is_up():
    low = sent(np.full(6, 30.), 0., np.linspace(.35, .6, 6)-DIP*30.)
    got = found(np.vstack((surface(-DIP), low)))
    assert len(got) == 1 and abs(got[0]['x']-30.) < 1.


def test_without_road_returns_the_threshold_stays():
    """Three returns cannot tell a tilt. The ground threshold is the previous one."""
    assert len(radar_points(sent([20., 20., 20.], 0., .3).tobytes())) == 3
    assert len(radar_points(sent([20., 20., 20.], 0., .2).tobytes())) == 0


def late_bend(x):
    """Straight for 20 m, then to the right: 3.75 m at 45 m."""
    return .006*np.maximum(0., x-20.)**2


def late_image(reach=80.):
    im = np.full((540, 960, 4), 60, np.uint8)
    for row in range(283, 540):
        x = F*1.6/(row-270)+.8
        if x > reach:continue
        for side in (-1.78, 1.78):
            u, half = 480+F*(late_bend(x)+side)/(x-.8), max(1., .06*F/(x-.8))
            im[row, max(0, int(u-half)):max(0, int(u+half)+1), :3] = 230
    return im


def test_the_borders_are_followed_into_a_bend_that_starts_late():
    im = late_image()
    road, _, ok = Corridor().read(im, (0., 0., 0.), (40., 0.))
    far = follow_borders(im, road)
    at = lambda r, x: np.interp(x, *r.T)
    assert ok and abs(at(road, 45.)-late_bend(45.)) > 1.5
    assert abs(at(far, 45.)-late_bend(45.)) < .6
    near = far[far[:, 0] <= 22.]
    assert np.array_equal(near, road[road[:, 0] <= 22.]) and (np.diff(far[:, 0]) > 0).all() and far[-1, 0] >= 80.


def test_without_far_paint_the_bend_measured_so_far_is_continued():
    im = late_image(reach=23.)
    road, _, ok = Corridor().read(im, (0., 0., 0.), (40., 0.))
    far = follow_borders(im, road)
    assert ok and np.isfinite(far).all() and abs(np.interp(45., *far.T)-np.interp(45., *road.T)) < 1.


def test_the_bend_goes_on_once_the_paint_ends():
    """Required a straight end before. Independent scenes of Town03/05 decided for the bend, by a rule set beforehand."""
    im = late_image(reach=32.)
    road, _, ok = Corridor().read(im, (0., 0., 0.), (40., 0.))
    far = follow_borders(im, road)
    assert ok and abs(np.interp(30., *far.T)-late_bend(30.)) < .3
    bend = np.diff(far[(far[:, 0] >= 34.) & (far[:, 0] <= 50.), 1], 2)
    assert (bend > 0).all() and abs(np.interp(45., *far.T)-late_bend(45.)) < 1.


def captured(folder, monkeypatch, radar):
    from evidence import from_capture
    folder.mkdir()
    for age in (30, 20, 10, 0):
        np.savez(folder/f'scene_occluded_ped_{age}.npz', frame=100-age, arr_0=late_image(), radar=radar.ravel(),
                 hist=np.array([[-age*.05*V, 0., 0., V, 0., 0., 0.]]), command=np.array([0., 1., 0., 0.]))
    (folder/'input.json').write_text(json.dumps(dict(frame=100, navigation=dict(
        frame=100, forward_m=40., right_m=0., maneuver='straight'))))
    monkeypatch.setenv('ASTRA_INPUT_DIR', str(folder))
    none = lambda *a: []
    return from_capture(none, none, lambda *a: np.zeros((0, 1, 1), bool), navigation=True)[1]


def test_the_keyframe_perception_uses_the_followed_borders(tmp_path, monkeypatch):
    assert captured(tmp_path/'rail', monkeypatch, raw(45., 0.)) == []
    assert len(captured(tmp_path/'car', monkeypatch, raw(45., 3.75))) == 1


def test_the_follower_uses_the_followed_borders(tmp_path):
    from trajectory_tracker import Follow
    for name, y, n in (('rail', 0., 0), ('car', 3.75, 1)):
        f = Follow()
        (tmp_path/name).mkdir()
        folder = tick(tmp_path/name/'0', 10, V, straight_plan(10, V))
        late_image().tofile(folder/'front.bgra')
        raw(45., y).tofile(folder/'radar.f32')
        m = json.loads((folder/'input.json').read_text())
        m['navigation'].update(right_m=0., forward_m=40.)
        (folder/'input.json').write_text(json.dumps(m))
        f.decide(folder)
        assert len(f.radar.predict(10, (0., 0., 0.))) == n, name
