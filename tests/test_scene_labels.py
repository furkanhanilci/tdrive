"""Labels for the language models come from recorded motion, never from a model."""
import numpy as np

from scene_labels import label

T = np.r_[0., .5*np.arange(1, 9)]
LANE = np.c_[np.arange(0., 70.), np.zeros(70), np.zeros(70)]


def mover(x, y, vx=0., vy=0., half=(2.4, 1.)):
    return np.array([[1, x+vx*t, y+vy*t, 0., 0., vx, vy, *half, .8] for t in T])


def scene(actors, tags, v=8., light='None', ego=None):
    return label(mover(0., 0., v) if ego is None else ego, np.stack(actors, 1) if actors else np.zeros((9, 0, 10)), tags, LANE, light)


def test_an_empty_road():
    assert scene([], []) == dict(lead='absent', pedestrian='absent', signal='irrelevant', stop=False)


def test_parked_waiting_and_moving_leads():
    """Every sixth recorded vehicle has its hand brake on. The others stand because of traffic."""
    far = mover(0., 50.)
    car = 'vehicle.a'
    assert scene([mover(20., 0.)], [car])['lead'] == 'parked'
    assert scene([far, mover(20., 0.)], [car]*2)['lead'] == 'waiting'
    assert scene([far, mover(20., 0., 6.)], [car]*2)['lead'] == 'moving'
    assert scene([mover(20., 0., 6.)], [car])['lead'] == 'moving'          # released


def test_the_nearest_vehicle_in_the_own_lane_is_the_lead():
    car = 'vehicle.a'
    assert scene([mover(20., 3.5)], [car])['lead'] == 'absent'
    assert scene([mover(-15., 0.)], [car])['lead'] == 'absent'
    assert scene([mover(55., 0.)], [car])['lead'] == 'absent'
    assert scene([mover(30., 0.), mover(15., 0., 5.)], [car]*2)['lead'] == 'moving'


def test_pedestrians():
    w, small = 'walker.a', (.2, .2)
    assert scene([mover(15., .5, half=small)], [w])['pedestrian'] == 'crossing'
    assert scene([mover(15., 5., 0., -1.4, half=small)], [w])['pedestrian'] == 'approaching'
    assert scene([mover(15., 5., 0., 1.4, half=small)], [w])['pedestrian'] == 'absent'
    assert scene([mover(15., 9., half=small)], [w])['pedestrian'] == 'absent'


def test_light_and_stop():
    assert scene([], [], light='Red')['signal'] == 'red' and scene([], [], light='Yellow')['signal'] == 'amber'
    halt = mover(0., 0.)
    halt[:, 1], halt[:, 5] = np.minimum(8*T-T**2*1.5, 10.), np.maximum(8-3*T, 0)
    assert scene([], [], ego=halt)['stop'] and scene([], [], ego=mover(0., 0.))['stop']
