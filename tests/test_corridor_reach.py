"""The camera corridor ends at 33 m. Beyond it a lane must not be assumed to run straight ahead."""
import numpy as np
import pytest

import mapfree
from astra_policy import geometry
from mapfree import Corridor, F


def view(bend):
    """Two painted lines y = bend*x^2 +/- 1.78 m on flat ground, front camera at .8 m, 1.6 m high."""
    im = np.zeros((540, 960, 4), np.uint8)
    for x in np.arange(3.5, 60., .02):
        row = int(round(270+F*1.6/(x-.8)))
        for side in (-1.78, 1.78):
            y = bend*x*x+side
            a, b = (int(round(480+F*(y+w)/(x-.8))) for w in (-.07, .07))
            if 0 <= row < 540 and b > 0 and a < 960:
                im[row, max(a, 0):b+1, :3] = 220
    return im


@pytest.mark.parametrize('bend', [-.004, .004])
def test_a_bend_continues_past_the_last_corridor_point(bend):
    road, _, ok = Corridor().read(view(bend), (0., 0., 0.), (30., bend*900))
    assert ok
    at = lambda x: np.interp(x, *road.T)
    assert abs(at(30.)-bend*900) < .35
    slope = (at(33.)-at(32.))
    assert at(50.)-at(33.) == pytest.approx(17*slope, abs=1e-6)          # same heading, not flat
    fast = geometry(13.9, road, 0.)[1]                                    # constant speed, 55.6 m
    assert abs(fast[-1, 1]) > abs(at(33.))+.8*abs(17*slope)
    assert road[-1, 0] >= 13.9*4+16                                       # covers the longest candidate


def test_the_measured_part_and_the_next_frame_stay_the_same(monkeypatch):
    im, poses = view(.004), [(0., 0., 0.), (.7, 0., .004), (1.4, .01, .008)]
    new = Corridor()
    rows = [new.read(im, p, (30., 3.6)) for p in poses]+[new.read(0*im, (2.1, .02, .01), (30., 3.6))]
    monkeypatch.setattr(mapfree, 'extend', lambda road: road)
    old = Corridor()
    base = [old.read(im, p, (30., 3.6)) for p in poses]+[old.read(0*im, (2.1, .02, .01), (30., 3.6))]
    for (a, n, ok), (b, m, k) in zip(rows, base):
        assert len(b) == 36 and np.array_equal(a[:36], b) and (n, ok) == (m, k)
