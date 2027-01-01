"""Above the nominal 50 km/h only on a straight, empty road whose painted lane is read to 50 m, and only when a run asks.

The locked routes never ask, so their speed stays at the target of the recipe.
"""
import json

import numpy as np
import pytest

from test_radar_far import late_image
from test_safety_continuity import lead, straight_plan, tick
from trajectory_tracker import Follow
from vcu import request


def drive(root, n=80, v=50/3.6, ceiling=60, picture=None, tracks=(), navigation=None, f=None, start=10):
    """`n` consecutive ticks at speed `v`. Returns the speed limits in km/h and the last decision."""
    f, caps, d = f or Follow(), [], None
    root.mkdir(exist_ok=True)
    for i in range(start, start+n):
        folder = tick(root/str(i), i, v, straight_plan(i, v+2.), tracks=tracks)
        if picture is not None:
            picture.tofile(folder/'front.bgra')
        m = json.loads((folder/'input.json').read_text())
        m['state'].update(hist=[0., 0., 0., v, 0., 0., 0.])
        if ceiling:
            m['ceiling_kmh'] = ceiling
        m['navigation'].update(navigation or {})
        (folder/'input.json').write_text(json.dumps(m))
        d = f.decide(folder)
        caps.append(f.cap*3.6)
    return caps, d, f


def test_a_run_that_does_not_ask_keeps_its_target(tmp_path):
    caps, d, _ = drive(tmp_path/'a', ceiling=None)
    assert max(caps) == pytest.approx(50.) and d['vcu']['speed'] <= 50/3.6+1e-9


def test_a_straight_empty_road_opens_sixty_after_a_second(tmp_path):
    caps, d, _ = drive(tmp_path/'a')
    assert max(caps[:19]) == pytest.approx(50.) and caps[-1] == pytest.approx(60.)
    assert 50/3.6 < d['vcu']['speed'] <= 60/3.6


@pytest.mark.parametrize('why', ['bend', 'car', 'unmarked', 'turn'])
def test_anything_less_keeps_fifty(tmp_path, why):
    more = dict(bend=dict(picture=late_image()), car=dict(tracks=[dict(lead(55.), vx=50/3.6)]),
                unmarked=dict(picture=np.full((540, 960, 4), 90, np.uint8)),
                turn=dict(navigation=dict(maneuver='left')))[why]
    caps, *_ = drive(tmp_path/'a', **more)
    assert max(caps) == pytest.approx(50.)


def test_the_limit_returns_gently(tmp_path):
    _, _, f = drive(tmp_path/'a')
    caps, d, _ = drive(tmp_path/'a', n=45, v=60/3.6, tracks=[dict(lead(58.), vx=60/3.6)], f=f, start=90)
    step = np.diff(np.r_[60., caps])/3.6/.05
    assert step.min() >= -1.51 and caps[-1] == pytest.approx(50.)


def test_the_vehicle_interface_ends_at_sixty():
    request(60/3.6, 0., 0.)
    with pytest.raises(ValueError):
        request(61/3.6, 0., 0.)
