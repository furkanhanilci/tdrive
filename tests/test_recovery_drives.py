"""Recovery drives: the teacher is pushed aside and stopped now and then. Only what the car does changes, never the label."""
import math

import numpy as np

from collect import specs
from route_judge import Progress
from teacher import disturb, expert, pedals
from test_demonstrator import bend


def drive(line, seed, ticks=480):
    x, y = line[0]
    yaw, v, p, log = math.atan2(*(line[1]-line[0])[::-1]), 0., Progress(line), []
    for n in range(ticks):
        s, side = p.step(x, y)
        gas, steer, brake = disturb(n, seed, v, *pedals(expert(dict(x=x, y=y, yaw=yaw, kmh=3.6*v, light=None, actors=()), line, None, 50, s), v))
        v = max(0., v+.05*(5*(gas-min(.44, .049*v))-8*brake))
        yaw += .05*v*math.tan(steer*math.radians(70))/2.85
        x, y = x+.05*v*math.cos(yaw), y+.05*v*math.sin(yaw)
        log.append((side, v))
    return np.array(log)


def test_the_car_leaves_the_centre_on_both_sides_and_comes_back():
    straight = np.c_[np.arange(0, 900, 5.), np.zeros(180)]
    sides = []
    for i, line in enumerate((straight, bend(1), bend(-1))):
        for seed in range(6):
            side = drive(line, seed)[:, 0]
            assert .3 < np.abs(side).max() < 1.2, (i, seed, np.abs(side).max())       # the lane ends at 1.75 m
            sides += list(side) if not i else []
    sides = np.array(sides)
    assert sides.min() < -.3 and sides.max() > .3 and .05 < np.mean(np.abs(sides) > .25) < .6


def test_it_stands_and_starts_again():
    v = drive(np.c_[np.arange(0, 900, 5.), np.zeros(180)], 3)[:, 1]
    rest = v[100:] < .1
    assert 1 <= np.sum(rest[1:] & ~rest[:-1]) <= 3 and v[-60:].max() > 3.


def test_the_list_uses_new_roads_of_the_training_town_only():
    new = list(specs('recover'))
    old = [*specs('expert'), *[s for q in (307, 431, 719) for r in (1, 2, 3) for s in specs('round', 'E2', q, r)]]
    assert len(new) == 12 and {s['town'] for s in new} == {'Town12'} and not {s['seed'] for s in new} & {s['seed'] for s in old}
    assert all(s['driver'] == 'expert' and s['disturb'] for s in new) and not any(s.get('disturb') for s in old)
    assert {s['kind'] for s in new} >= {'turn_left', 'turn_right', 'left', 'right', 'straight'}
