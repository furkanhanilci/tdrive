"""A wrong earlier reading must not hold the corridor on the neighbouring line. A parked car never recovered from it."""
import numpy as np
import pytest

from mapfree import Corridor
from test_corridor_reach import view
from vision import to_world

POSE = (0., 0., 0.)


@pytest.mark.parametrize('bend', [-.004, 0., .004])
@pytest.mark.parametrize('shift', [-1.6, 1.6])
def test_a_parked_car_recovers_from_a_wrong_memory(bend, shift):
    d = np.arange(-2., 34.)
    corridor = Corridor()
    corridor.last = [to_world(POSE, x, y) for x, y in zip(d, bend*d*d+shift)]
    for _ in range(3):
        road, _, ok = corridor.read(view(bend), POSE, (30., bend*900))
    assert ok
    assert np.abs(np.interp([0., 10., 20.], *road.T)-bend*np.array([0., 100., 400.])).max() < .3


def test_a_correct_memory_survives_a_coarse_goal():
    """The sparse goal is only a hint. It must not pull a well supported corridor off the paint."""
    corridor, im = Corridor(), view(.004)
    corridor.read(im, POSE, (30., 3.6))
    for aim in ((30., -3.), (30., 9.)):
        road, _, ok = corridor.read(im, POSE, aim)
        assert ok and abs(np.interp(20., *road.T)-1.6) < .3


def test_without_paint_the_memory_is_still_carried():
    corridor, im = Corridor(), view(.004)
    before = corridor.read(im, POSE, (30., 3.6))[0]
    road, support, ok = corridor.read(0*im, POSE, (30., 3.6))
    assert not ok and support == 0
    assert np.abs(road[:36, 1]-before[:36, 1]).max() < .5
