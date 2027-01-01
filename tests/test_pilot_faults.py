"""Four faults of the second pilot: paint of a parking bay, a sign taken for a yellow lamp, the last contact, the simulator's memory."""
import json

import numpy as np
import pytest

from continuous_runtime import leaked
from heads import LampTracker
from mapfree import F, Corridor
from route_judge import judge
from test_learned_lamps import ROAD, patch

POSE = (0., 0., 0.)
NOTHING = dict(seen=True, label='unknown', z=None)


def street():
    """Dashes on the left of the own lane and the ends of parking bay marks 1.3 m beyond its right side.

    The bay marks carry more paint, the dashes enough (20 of 80 points) to be fitted at all.
    """
    im = np.zeros((540, 960, 4), np.uint8)
    for x in np.arange(3.5, 60., .02):
        row = int(round(270+F*1.6/(x-.8)))
        for y, on in ((-1.78, x % 6 < 3.5), (3.08, x % 2.7 < 1.9)):
            a, b = (int(round(480+F*(y+w)/(x-.8))) for w in (-.07, .07))
            if on and 0 <= row < 540 and b > 0 and a < 960:
                im[row, max(a, 0):b+1, :3] = 220
    return im


def test_the_lane_that_leads_to_the_target_wins_over_stronger_paint_beside_it():
    c, d = Corridor(), np.arange(-2., 34.)
    c.last = [(float(x), 1.3) for x in d]                             # where the pilot car stood for 25 s
    for _ in range(3):
        road, _, ok = c.read(street(), POSE, (30., 0.))
    assert ok and np.abs(np.interp([5., 10., 15.], *road.T)).max() < .5


def hold(label='yellow'):
    lamp = LampTracker()
    lamp.confirm(dict(seen=True, label=label, z=40.), 0., 1.)
    assert lamp.target is not None
    return lamp


def run(lamp, im, seconds, v=0.):
    for _ in range(int(seconds*20)):
        lamp.step(im, ROAD, v)
    return lamp.target


DARK = np.full((540, 960, 4), 140, np.uint8)


def test_a_yellow_that_never_turns_red_was_no_lamp():
    lamp = hold()
    assert run(lamp, DARK, 4.) is not None                            # a real one is red after three seconds
    assert run(lamp, DARK, 2.) is None
    lamp.confirm(dict(seen=True, label='yellow', z=40.), 0., 1.)
    assert lamp.target is None and run(lamp, patch(), 1.) is None     # the same sign again
    run(lamp, DARK, 2., v=6.)
    lamp.confirm(dict(seen=True, label='yellow', z=40.), 0., 1.)
    assert lamp.target is not None                                    # another place


def test_a_red_is_held_as_before():
    assert run(hold('red'), DARK, 60.) is not None
    lamp = hold()
    run(lamp, DARK, 3.)
    lamp.confirm(dict(seen=True, label='red', z=40.), 0., 0.)
    assert run(lamp, DARK, 60.) is not None
    lamp = hold()
    run(lamp, DARK, 6.)
    lamp.confirm(dict(seen=True, label='red', z=40.), 0., 0.)         # doubt is about yellow only
    assert run(lamp, DARK, 60.) is not None


def test_the_judge_keeps_the_contact_that_ended_the_drive(tmp_path):
    (tmp_path/'spec.json').write_text(json.dumps(dict(id='a', arm='b', traffic_seed=1, line=[[0., 0.], [100., 0.]], finish_m=50.)))
    row = lambda k, c: json.dumps(dict(frame=k, x=.5*k, y=0., kmh=36., contacts=c))
    (tmp_path/'referee.jsonl').write_text('\n'.join(row(k, [20] if k == 20 else []) for k in range(1, 21)))
    (tmp_path/'ticks.jsonl').write_text('\n'.join(json.dumps(dict(decision=dict(frame=k), interface='MRC')) for k in range(5, 20)))
    r = judge(tmp_path)
    assert r['contacts'] == 1 and not r['success']
    assert r['ticks'] == 15 and r['mrc'] == 1.


def test_only_memory_the_simulator_did_not_take_counts():
    assert leaked([83., 5913.], [83., 6025.], [{}, dict(world=5470.5)], [{}, dict(world=5582.5)]) == pytest.approx([0., 0.])
    assert leaked([83., 5913.], [183., 6025.], [{}, dict(world=5470.5)], [{}, dict(world=5582.5)]) == pytest.approx([100., 0.])
    assert leaked([83., 5913.], [83., 5990.], [{}, dict(world=5470.5)], [{}, dict(world=5400.)]) == pytest.approx([0., 147.5])
    assert leaked([83., 5913.], [83., 6025.], [{}, {}], [{}, dict(world=None)]) == pytest.approx([0., 112.])
