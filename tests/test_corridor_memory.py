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


def turn(slope, bend, offset=0.):
    from mapfree import F
    im = np.zeros((540, 960, 4), np.uint8)
    for x in np.arange(3.5, 60., .02):
        row = int(round(270+F*1.6/(x-.8)))
        for side in (-1.78, 1.78):
            y = offset+slope*x+bend*x*x+side
            a, b = (int(round(480+F*(y+w)/(x-.8))) for w in (-.07, .07))
            if 0 <= row < 540 and b > 0 and a < 960:
                im[row, max(a, 0):b+1, :3] = 220
    return im


@pytest.mark.parametrize('side', [-1, 1])
def test_a_sharp_turn_stays_in_view(side):
    """The lane leaves a 4 m wide strip within 10 m although the camera still sees both borders."""
    truth = lambda x: side*(.35*x+.012*x*x)
    d = np.arange(-2., 34.)
    corridor = Corridor()
    corridor.last = [to_world(POSE, x, truth(x)+.3) for x in d]           # held through the turn, .3 m off
    for _ in range(3):
        road, support, ok = corridor.read(turn(side*.35, side*.012), POSE, (16., truth(16.)))
    assert ok and support >= 30
    assert max(abs(np.interp(x, *road.T)-truth(x)) for x in (0., 5., 10., 15.)) < .35


@pytest.mark.parametrize('offset', [-.9, .9])
def test_a_first_look_finds_the_lane_of_a_displaced_car(offset):
    """Without memory and with a goal straight ahead the borders lie near the edge of one search band."""
    road, _, ok = Corridor().read(turn(0., 0., offset), POSE, (40., offset))
    assert ok and abs(np.interp(0., *road.T)-offset) < .2


def test_a_few_bright_specks_are_no_lane():
    """Kerbs and shadows on an unmarked road gave 9 to 16 points. The car followed them 3 m out of its lane."""
    from mapfree import F
    im = np.zeros((540, 960, 4), np.uint8)
    for x in np.r_[np.arange(5., 8., .02), np.arange(15., 16., .02)]:             # pieces of one border, 13 points
        row = int(round(270+F*1.6/(x-.8)))
        a, b = (int(round(480+F*(1.78+w)/(x-.8))) for w in (-.07, .07))
        im[row, a:b+1, :3] = 220
    _, support, ok = Corridor().read(im, POSE, (40., 0.))
    assert 8 <= support < 20 and not ok
