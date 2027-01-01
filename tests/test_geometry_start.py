"""The geometric family starts at the car. A path that begins on a lane .8 m away is not drivable."""
import numpy as np
import pytest
from astra_policy import geometry

def lane(offset, slope):
    x = np.arange(-2., 81.)
    return np.c_[x, offset + slope * x]

ASIDE = [(-.75, -.21), (.75, .21), (.8, 0.), (-.4, .1)]

@pytest.mark.parametrize('offset,slope', ASIDE)
@pytest.mark.parametrize('v', [0., .4, 5., 13.9])
def test_no_candidate_moves_sideways_without_moving_forward(v, offset, slope):
    for path in geometry(v, lane(offset, slope), .5):
        step = np.diff(np.vstack(([0., 0.], path[:, :2])), axis=0)
        assert (abs(step[:, 1]) <= .5 * step[:, 0] + 1e-9).all()

@pytest.mark.parametrize('offset,slope', ASIDE)
@pytest.mark.parametrize('v', [5., 13.9])
def test_moving_candidate_reaches_the_lane(v, offset, slope):
    road = lane(offset, slope)
    path = geometry(v, road, 0.)[1]
    far = path[:, 0] >= max(8., 3 * v)
    assert far.any()
    np.testing.assert_allclose(path[far, 1], np.interp(path[far, 0], *road.T), atol=1e-9)
    np.testing.assert_allclose(path[far, 2], np.arctan(slope), atol=1e-9)

# 430 recorded keyframes: up to .24 rad below 8 m/s, never above .59 m and .062 rad beyond it.
# Outside that range (.75 m with .21 rad at 50 km/h) the merge needs 3.7 m/s2 and M13 refuses above 3.2.
@pytest.mark.parametrize('v,offset,slope', [(v, *c) for v in (2., 5.) for c in ASIDE]
                         + [(13.9, -.6, -.065), (13.9, .6, .065), (13.9, .8, 0.), (13.9, -.4, .1)])
def test_merge_stays_gentle(v, offset, slope):
    path = geometry(v, lane(offset, slope), 0.)[1]
    yaw = np.r_[0., path[:, 2]]
    assert abs(np.diff(yaw) / .5 * v).max() < 2.                     # lateral acceleration, m/s2
    assert abs(path[0, 2]) < .2

def test_centred_car_keeps_the_same_paths():
    x = np.arange(-2., 81.)
    road = np.c_[x, .002 * x ** 2]
    path = geometry(8., road, 0.)[1]
    np.testing.assert_allclose(path[:, 1], np.interp(path[:, 0], *road.T), atol=.01)
