"""Labels and budgets of the learning arms of the ready model."""
import math
from collections import Counter

import numpy as np

from ready_learn import ARMS, STEPS, labels, schedule

LINE = [(5.*i, 0.) for i in range(60)]


def state(**k):
    return dict(dict(x=50., y=0., yaw=0., kmh=36., light=None, actors=[]), **k)


def test_the_path_has_one_point_per_metre_and_leads_back_to_the_lane():
    path, pace = labels(state(y=1.), LINE, None, 50, 50.)
    assert path.shape == (20, 2) and pace.shape == (10, 2) and np.allclose(path[0], 0, atol=1e-6)
    assert np.allclose(path[:, 0], np.arange(20), atol=.05) and abs(path[-1, 1]+1.) < .05 and (np.diff(path[:, 1]) <= 1e-9).all()


def test_the_path_stays_when_the_car_has_to_stand():
    car = [7, 'vehicle', 58., 0., 0., 0., 0., 2.4, 1.]
    path, pace = labels(state(kmh=0., actors=[car]), LINE, None, 50, 50.)
    assert path[-1, 0] > 18.9 and pace[-1, 0] < 1.


def test_the_pace_is_read_every_quarter_second():
    _, pace = labels(state(), LINE, None, 36, 50.)
    assert np.allclose(pace[:, 0], 10*.25*np.arange(1, 11), atol=.4)


def test_labels_are_in_the_axes_of_the_car():
    a, _ = labels(state(yaw=math.radians(10)), LINE, None, 50, 50.)
    assert a[-1, 1] < -2.5


def test_every_arm_gets_the_same_drives_examples_and_steps():
    for arm in ARMS:
        for seed in (307, 431, 719):
            s = schedule(arm, seed)
            assert sum(r['steps'] for r in s) == STEPS and sum(len(r['expert'])+len(r['own']) for r in s) == 20
    assert all(not r['own'] for a in ('T1', 'T2') for r in schedule(a, 307)) and len(schedule('T3', 307)) == 4
    own = [x['id'] for a in ('T3', 'T4') for q in (307, 431, 719) for r in schedule(a, q) for x in r['own']]
    assert max(Counter(own).values()) == 1 and len(own) == 72
    roads = lambda a: [x['seed'] for r in schedule(a, 307) for x in r['own']]
    assert roads('T3') == roads('T4')
