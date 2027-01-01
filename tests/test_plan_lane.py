"""Plans are made and judged on the lane as far as its borders can be followed, not on its straight continuation.

At 50 km/h a plan reaches 40 m in 3 s, the fit ends at 22 m. Before a bend the Geo family was drawn beside the
lane, passed the check against the same continuation and stopped the car once the bend came into the fit.
"""
import json

import numpy as np
import pytest

from test_radar_far import late_bend, late_image
from test_safety_continuity import lead, straight_plan, tick

V = 13.


@pytest.fixture
def episode(monkeypatch):
    """The real policy up to the world model, whose answer is not needed for the pools."""
    import continuous_policy as c
    from control import Lateral
    from heads import LampTracker
    from longitudinal import Longitudinal
    from mapfree import Corridor

    class Reached(Exception):
        pass

    def receive(path, deadline):
        if path.name == 'world.json':
            raise Reached
        return {}
    packet = dict(tracks=[], lamps=[], scores=[], horizons=[], semantic_json=None, flow=[], dit=[])
    monkeypatch.setenv('ASTRA_PIPELINE', '1')
    monkeypatch.setattr(c, 'receive', receive)
    monkeypatch.setattr(c, 'validate_packet', lambda *a: packet)
    monkeypatch.setattr(c, 'semantic', lambda *a: ('CRUISE', 0.))
    e = c.Episode.__new__(c.Episode)
    e.arm, e.reference, e.last, e.delta = 'full', None, 0, 0.
    e.lamp, e.corridor, e.lon, e.lat = LampTracker(), Corridor(), Longitudinal(), Lateral()

    def run(folder, tracks=()):
        packet['tracks'] = list(tracks)
        folder.mkdir()
        np.savez(folder/'scene_occluded_ped_0.npz', frame=10, hist=np.array([[0., 0., 0., V, 0., 0., 0.]]), a=0.,
                 gear=3, pitch=0., vy=0., r=0., arr_0=late_image(), radar=np.zeros(0, np.float32))
        (folder/'input.json').write_text(json.dumps(dict(
            frame=10, capture_ns=1, target_kmh=50, previous_steer=0.,
            navigation=dict(frame=10, forward_m=40., right_m=0., maneuver='straight'))))
        with pytest.raises(Reached):
            e.decide(folder)
        return json.loads((folder/'forecast.json').read_text())
    return run


def test_geo_plans_follow_the_bend_ahead(episode, tmp_path):
    for p in episode(tmp_path/'a')['pools']['geo']:
        p = np.array(p)
        seen = p[p[:, 0] < 46.]
        assert abs(seen[:, 1]-late_bend(seen[:, 0])).max() < .6


def clearance(folder, obj):
    from trajectory_tracker import Follow
    folder = tick(folder, 10, V, straight_plan(10, V), tracks=[obj])
    late_image().tofile(folder/'front.bgra')
    return Follow().decide(folder)['qp']['clearance']


def test_the_follower_measures_the_gap_along_the_bend_ahead(tmp_path):
    beside, inside = lead(42.), lead(42., y=float(late_bend(44.46)))
    assert clearance(tmp_path/'beside', beside) > 1000.
    assert clearance(tmp_path/'inside', inside) < 45.
