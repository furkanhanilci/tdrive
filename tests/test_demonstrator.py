"""The teacher drives its own demonstrations. A simple bicycle car stands in for the simulator."""
import math

import numpy as np

from route_judge import Progress
from teacher import expert, pedals


def drive(line, junction=None, light=None, actors=(), ticks=600, kmh=50):
    x, y = line[0]
    yaw, v, p, log = math.atan2(*(line[1]-line[0])[::-1]), 0., Progress(line), []
    for _ in range(ticks):
        s, side = p.step(x, y)
        state = dict(x=x, y=y, yaw=yaw, kmh=3.6*v, light=light, actors=actors)
        gas, steer, brake = pedals(expert(state, line, junction, kmh, s), v)
        assert 0 <= gas <= 1 and -1 <= steer <= 1 and 0 <= brake <= 1 and not (gas and brake)
        # Measured on the simulator's car: gas .44 only holds 9 m/s, gas .5 gives 1.3 m/s2 at 4 m/s, and .42 holds 16.5 m/s.
        v = max(0., v+.05*(5*(gas-min(.44, .049*v))-8*brake))
        yaw += .05*v*math.tan(steer*math.radians(70))/2.85
        x, y = x+.05*v*math.cos(yaw), y+.05*v*math.sin(yaw)
        log.append((s, side, v))
    return np.array(log)


def bend(sign, radius=30.):
    a = np.arange(0, math.pi/2, 5/radius)
    first = np.c_[np.arange(0, 60, 5.), np.zeros(12)]
    arc = np.c_[60+radius*np.sin(a), sign*radius*(1-np.cos(a))]
    return np.r_[first, arc, arc[-1]+np.c_[np.zeros(60), sign*np.arange(5, 305, 5.)]]


def test_it_stays_on_the_route_through_both_bends():
    for sign in (-1, 1):
        log = drive(bend(sign))
        assert log[-1, 0] > 200 and np.abs(log[:, 1]).max() < .6, (sign, log[-1], np.abs(log[:, 1]).max())


def test_it_reaches_the_speed_of_a_free_road():
    log = drive(np.c_[np.arange(0, 900, 5.), np.zeros(180)])
    assert 12.9 < log[-1, 2] < 14.3 and log[:, 2].max() < 14.6 and log[300, 2] > 11. and np.abs(log[:, 1]).max() < .05


def test_it_stops_before_a_red_light_and_behind_a_standing_car():
    line = np.c_[np.arange(0, 400, 5.), np.zeros(80)]
    junction = (line[:, 0] >= 150) & (line[:, 0] < 170)
    log = drive(line, junction, 'Red')
    assert log[-1, 2] < .2 and 130 < log[-1, 0] < 147.6
    log = drive(line, actors=[[1, 'vehicle', 150., 0., 0., 0., 0., 2.4, 1.]])
    assert log[-1, 2] < .2 and 130 < log[-1, 0] < 145.2


def test_no_runner_loads_the_teacher_unless_it_demonstrates():
    import ast
    from pathlib import Path
    for f in ('run_main', 'run_route', 'layered', 'observations', 'main_score', 'campaign'):
        for node in ast.parse(Path(f'thesis/{f}.py').read_text()).body:
            assert 'teacher' not in (getattr(node, 'module', None) or '') and 'dataset' not in (getattr(node, 'module', None) or ''), f
