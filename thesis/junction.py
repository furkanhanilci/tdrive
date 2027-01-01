"""Reference of the corridor screen through a junction, where the own lane has no paint.

Approved for the thesis branch. The camera corridor stays the first choice. A plan it refuses may still pass
within the same metre of this curve, built only from the sparse target and the turn command: straight on, one
bend, and out through the target at a right angle to the road the turn began on. Such a plan is driven slowly.
Emergency braking, hazards, red lights and the plan age are not touched.
"""
import math

import numpy as np

from mapfree import LIMIT

SLOW = 20/3.6
RADIUS = dict(left=12., right=8.)            # chosen on two recorded turns in Town12
NEAR = 3.                                    # m between a lane that leads to the target and the target
SIDEWAYS, EASE, KEEP = 2.2, 1.5, 60          # m/s2 in the bend, m/s2 towards it, ticks the turn outlives its command


def _wrap(a):
    return (a+math.pi) % (2*math.pi)-math.pi


def _out(p, h, far=50.):
    return np.r_[p, p[-1]+np.linspace(.25, far, 200)[:, None]*[math.cos(h), math.sin(h)]]


def _arc(x, y):
    """Circle from the car to the target, and its radius."""
    if abs(y) < .05:
        return _out(np.zeros((1, 2)), 0.), math.inf
    r, whole = (x*x+y*y)/(2*y), 2*abs(math.atan2(y, x))
    a = np.linspace(0, min(math.pi, whole), 200)
    return _out(np.c_[abs(r)*np.sin(a), r*(1-np.cos(a))], math.copysign(a[-1], y)), abs(r)


def _corner(x, y, h, r):
    """Line, distance to its bend and radius. None where a target cannot be reached that way."""
    if abs(math.sin(h)) < .2:
        return None
    s = y/math.sin(h)
    e = x-s*math.cos(h)
    t = abs(math.tan(h/2))
    r = min(r, max(.5, min(e, s)/max(t, 1e-3)))
    k = r*t
    if min(e, s) < k-1e-9:
        return None
    a, g = np.linspace(0, abs(h), 100), math.copysign(1., h)
    bend = np.c_[e-k+r*np.sin(a), g*r*(1-np.cos(a))]
    return _out(np.r_[np.linspace(0, 1, 80, endpoint=False)[:, None]*[e-k, 0.], bend], h), e-k, r


def along(line, distance):
    """x, y and heading at distances along the line."""
    d = np.diff(line, axis=0)
    size = np.hypot(*d.T)
    at = np.r_[0., np.cumsum(size)]
    keep = size > 1e-6
    yaw = np.unwrap(np.arctan2(d[keep, 1], d[keep, 0]))
    return np.c_[np.interp(distance, at, line[:, 0]), np.interp(distance, at, line[:, 1]), np.interp(distance, .5*(at[1:]+at[:-1])[keep], yaw)]


def onward(future, line, look):
    """A plan shorter than the steering look-ahead goes on beside the curve. Speed still follows the plan."""
    path = np.vstack(([0., 0.], future))
    if np.hypot(*np.diff(path, axis=0).T).sum() >= look:
        return path
    at = np.r_[0., np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    i = int(np.hypot(*(line-path[-1]).T).argmin())
    rest = along(line, at[i]+np.arange(1., look+2.))[:, :2]
    return np.vstack((path, rest+path[-1]-line[i]))


class Junction:
    def __init__(self):
        self.entry = self.say = self.line = None
        self.frame, self.ahead, self.radius = 0, 0., math.inf

    def read(self, navigation, yaw, frame, seen=True):
        """The curve in body axes, or None where the painted lane alone decides."""
        self.goal = navigation['forward_m'], navigation['right_m']
        x, y, say = navigation['forward_m'], navigation['right_m'], navigation['maneuver']
        if say != 'straight':
            if say != self.say:
                self.entry, self.say = yaw, say
            self.frame = frame
        h = None
        if self.say:
            h = _wrap(self.entry+(math.pi/2 if self.say == 'right' else -math.pi/2)-yaw)
            if say == 'straight' and (abs(h) < .2 or frame-self.frame > KEEP):
                self.entry = self.say = h = None
        if h is None and seen:
            self.line = None
            return None
        found = _corner(x, y, h, RADIUS[self.say]) if h is not None else None
        if found is None:
            line, r = _arc(x, y)
            found = line, 0., r
        self.line, self.ahead, self.radius = found
        return self.line

    def choose(self, road, seen):
        """One line for a driver without plans: the paint if it is seen and leads to the target, else the curve."""
        if self.line is None or seen and np.hypot(*(np.asarray(road)-self.goal).T).min() < NEAR:
            return road
        return self.line

    def admits(self, path, knots=4):
        """The corridor limit, measured to the curve. Points the car has passed do not count."""
        if self.line is None:
            return False
        p = np.asarray(path)[:, :2]
        p = p[:knots][p[:knots, 0] > 0.]
        return bool(len(p) and max(np.hypot(*(self.line-q).T).min() for q in p) < LIMIT)

    def pace(self, v):
        """Speed limit on the curve, reached without a jump."""
        slow = min(SLOW, math.sqrt(SIDEWAYS*self.radius))
        return max(math.sqrt(slow*slow+2*EASE*self.ahead), v-1.)
