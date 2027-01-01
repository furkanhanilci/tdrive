"""The simulator takes acos of a rounded cosine for the compass. Due south that can leave the domain."""
import importlib
import math
import queue
import sys
import types
from types import SimpleNamespace as N

import pytest


@pytest.fixture
def rig(monkeypatch):
    monkeypatch.setitem(sys.modules, 'carla', types.ModuleType('carla'))
    monkeypatch.delitem(sys.modules, 'inertial', raising=False)
    r = importlib.import_module('inertial').Inertial.__new__(importlib.import_module('inertial').Inertial)
    r.queues = [queue.Queue(), queue.Queue()]
    yield r
    sys.modules.pop('inertial', None)


def put(r, frame, compass, ax=0., late=0.):
    v = lambda x: N(x=x, y=0., z=0.)
    r.queues[0].put(N(frame=frame, timestamp=frame*.05, latitude=0., longitude=0., altitude=0.))
    r.queues[1].put(N(frame=frame, timestamp=frame*.05+late, accelerometer=v(ax), gyroscope=v(0.), compass=compass))
    return r.sample(frame)


def test_the_undefined_compass_due_south_is_south(rig):
    first = put(rig, 1, math.nan)                                     # a road that starts due south
    assert first['compass_rad'] == math.pi and first['compass_undefined'] is True
    put(rig, 2, math.pi-.0004)
    assert put(rig, 3, math.nan)['compass_rad'] == put(rig, 4, math.nan)['compass_rad'] == math.pi
    assert 'compass_undefined' not in put(rig, 5, math.pi-.0004)


def test_anything_else_undefined_still_stops_the_drive(rig):
    put(rig, 2, 1.)
    with pytest.raises(ValueError, match='compass'):
        put(rig, 3, math.nan)                                         # the car did not point south
    put(rig, 4, 3.14)
    with pytest.raises(ValueError, match='accelerometer'):
        put(rig, 5, 3.14, ax=math.nan)
    with pytest.raises(ValueError, match='time'):
        put(rig, 6, 3.14, late=.01)
