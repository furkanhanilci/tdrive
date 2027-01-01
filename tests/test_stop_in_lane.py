"""A car that stops in a bend stays in its lane.

Recorded contact, 49 km/h in an 80 m bend: a stop plan was 1 s old, a few centimetres of it were left, and the line
from the car to that remainder turned the wheels out of the bend. The controlled stop then held this angle.

It still only brakes: no throttle, no path of its own, the same brake level, and the old angle without a lane.
"""
import json
import math

import numpy as np
import pytest

from mapfree import F
from test_safety_continuity import lane_image, straight_plan, tick
from trajectory_tracker import MAX_STEER, STOP_BRAKE, Follow

R, WHEELBASE = 80., 2.86
NO_PATH = dict(emergency=False, fallback='M11 abstained', frame=10, reference='none')


def centre(pose):
    """Body coordinates of a lane that is straight for 15 m and then turns right with radius R."""
    s = np.arange(-10., 90., .5)
    a = np.maximum(0., s-15.)/R
    x, y = np.minimum(s, 15.)+R*np.sin(a), R*(1-np.cos(a))
    dx, dy, c, n = x-pose[0], y-pose[1], math.cos(pose[2]), math.sin(pose[2])
    return np.c_[c*dx+n*dy, c*dy-n*dx]


def picture(line):
    im = np.full((540, 960, 4), 60, np.uint8)
    line = line[np.r_[True, np.diff(line[:, 0]) > .05]]
    for row in range(283, 540):
        x = F*1.6/(row-270)+.8
        if x > line[:, 0].max():
            continue
        slope = np.interp(x, line[1:, 0], np.diff(line[:, 1])/np.diff(line[:, 0]))
        for side in (-1.78, 1.78):
            u, half = 480+F*(np.interp(x, *line.T)+side*math.hypot(1, slope))/(x-.8), max(1., .06*F/(x-.8))
            im[row, max(0, int(u-half)):max(0, int(u+half)+1), :3] = 230
    return im


def on_lane(s):
    a = max(0., s-15.)/R
    return [min(s, 15.)+R*math.sin(a), R*(1-math.cos(a)), a]


def stop_plan(s, v):
    """Full braking from arc position `s`, as the hardest Geo plan: at rest after 2.1 s."""
    t = np.minimum(.5*np.arange(1, 9), v/6.5)
    o = on_lane(s)
    c, n = math.cos(o[2]), math.sin(o[2])
    path = []
    for d in v*t-3.25*t*t:
        x, y, h = on_lane(s+d)
        path.append([c*(x-o[0])+n*(y-o[1]), c*(y-o[1])-n*(x-o[0]), h-o[2]])
    return dict(straight_plan(0, v), path=path, frame=10), o


def stop(tmp_path, previous=0., v=49/3.6, s=0., plan=None, age=0):
    """Kinematic car steered by the follower until it rests. Returns commands and the largest lane offset."""
    f, pose, out, off = Follow(), on_lane(s), [], 0.
    steer, rate = previous, 0.
    for i in range(120):
        line = centre(pose)
        folder = tick(tmp_path/str(i), 10+age+i, v, plan[0] if plan else NO_PATH)
        picture(line).tofile(folder/'front.bgra')
        m = json.loads((folder/'input.json').read_text())
        goal = line[np.argmin(abs(np.hypot(*line.T)-30.)+1e3*(line[:, 0] < 0))]
        m['navigation'].update(forward_m=float(goal[0]), right_m=float(goal[1]))
        m['state'].update(hist=[*pose, v*math.cos(pose[2]), v*math.sin(pose[2]), 0., 0.], r=rate)
        m['previous_steer'] = steer
        if plan:
            m['plan']['origin'] = plan[1]
        (folder/'input.json').write_text(json.dumps(m))
        d = f.decide(folder)
        out.append(d)
        steer = d['vcu']['steer']/MAX_STEER if 'vcu' in d else d['cmd'][1]
        rate = v*math.tan(steer*MAX_STEER)/WHEELBASE
        pose[2] += .05*rate
        pose[0] += .05*v*math.cos(pose[2])
        pose[1] += .05*v*math.sin(pose[2])
        v = max(0., v+.05*d['vcu']['acceleration'] if 'vcu' in d else v-.05*6.)
        off = max(off, np.hypot(*centre(pose).T).min())
        if v == 0.:
            break
    return out, off


def test_a_stop_in_a_bend_recovers_from_wheels_turned_out(tmp_path):
    _, off = stop(tmp_path, previous=-.045/MAX_STEER, s=30.)
    assert off < .6


def test_a_nearly_used_up_stop_plan_keeps_the_wheels_in_the_bend(tmp_path):
    v = 49/3.6
    for age in (18, 19, 20, 21, 22, 23):
        # The car did not slow yet: the plan took effect late. It is .2 m inside of the lane centre.
        plan = stop_plan(30., v)
        f, x, folder = Follow(), on_lane(30.+v*.05*age), None
        x[0] += .2*math.sin(x[2]); x[1] -= .2*math.cos(x[2])
        f.delta = math.atan(WHEELBASE/R)
        folder = tick(tmp_path/str(age), 10+age, v, plan[0])
        picture(centre(x)).tofile(folder/'front.bgra')
        m = json.loads((folder/'input.json').read_text())
        m['plan']['origin'] = plan[1]
        m['state'].update(hist=[*x, v*math.cos(x[2]), v*math.sin(x[2]), 0., 0.], r=v/R)
        m['previous_steer'] = f.delta/MAX_STEER
        m['navigation'].update(forward_m=30., right_m=5.5)
        (folder/'input.json').write_text(json.dumps(m))
        d = f.decide(folder)
        angle = d['vcu']['steer'] if 'vcu' in d else d['cmd'][1]*MAX_STEER
        print(age, 'vcu' in d, d.get('fallback'), round(angle, 4))
        assert .02 < angle < .06, age


def test_a_late_stop_plan_ends_in_the_lane(tmp_path):
    v = 49/3.6
    _, off = stop(tmp_path, previous=math.atan(WHEELBASE/R)/MAX_STEER, v=v, s=30.+v*.05*18, plan=stop_plan(30., v), age=18)
    assert off < .6


def test_the_stop_only_ever_brakes(tmp_path):
    out, _ = stop(tmp_path)
    for d in out:
        assert 'vcu' not in d and not d['emergency'] and d['fallback'] and d['cmd'][0] == 0.
        assert 0. <= d['cmd'][2] <= STOP_BRAKE
    assert out[0]['cmd'][2] == STOP_BRAKE


def test_steering_moves_no_faster_than_in_normal_driving(tmp_path):
    out, _ = stop(tmp_path)
    angle = np.r_[0., [d['cmd'][1]*MAX_STEER for d in out]]
    assert abs(np.diff(angle)).max() <= .65*.05+1e-9


@pytest.mark.parametrize('v', [13., .5])
def test_without_a_lane_or_nearly_at_rest_the_angle_is_held(tmp_path, v):
    folder = tick(tmp_path/'a', 10, v, NO_PATH, marked=v < 1.)
    if v < 1.:
        picture(centre((10., 0., 0.))).tofile(folder/'front.bgra')
    m = json.loads((folder/'input.json').read_text())
    m['previous_steer'] = .123
    (folder/'input.json').write_text(json.dumps(m))
    d = Follow().decide(folder)
    assert d['fallback'] and d['cmd'][1] == .123


def test_driving_resumes_from_the_angle_the_stop_left(tmp_path):
    f = Follow()
    folder = tick(tmp_path/'a', 10, 10., NO_PATH)
    m = json.loads((folder/'input.json').read_text())
    m['previous_steer'] = .1
    (folder/'input.json').write_text(json.dumps(m))
    angle = f.decide(folder)['cmd'][1]*MAX_STEER
    d = f.decide(tick(tmp_path/'b', 11, 10., straight_plan(11, 10.)))
    assert abs(d['vcu']['steer']-angle) <= .65*.05+1e-9
