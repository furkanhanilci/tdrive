"""Teacher of every training arm. It reads the referee state, so only training code may import it."""
import math

import numpy as np

HEADWAY, GAP, ACCEL, BRAKE, HARDEST, SIDEWAYS = 1.4, 2.5, 1.8, 2.5, 6., 2.
HALF, WIDE, DT = 2.46, .92, .1
AT = .5*np.arange(1, 9)


def project(line, at, x, y):
    a, d = line[:-1], np.diff(line, axis=0)
    u = np.clip(((np.array([x, y])-a)*d).sum(1)/np.maximum((d**2).sum(1), 1e-9), 0, 1)
    gap = np.hypot(*(np.array([x, y])-a-u[:, None]*d).T)
    i = int(gap.argmin())
    side = d[i, 0]*(y-a[i, 1])-d[i, 1]*(x-a[i, 0])
    return float(at[i]+u[i]*(at[i+1]-at[i])), float(math.copysign(gap[i], side))


def expert(state, line, junction, target_kmh, start=None):
    """Four seconds from this very state, in body axes: back to the route centre, and as fast as the road allows.

    Others are assumed to keep their speed. `start` is the distance already driven, for a route that meets itself.
    """
    line = np.asarray(line, float)
    at = np.r_[0., np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    first = 0 if start is None else max(0, int(np.searchsorted(at, start-15.))-1)
    line, at = line[first:first+60], at[first:first+60]-at[first]
    junction = None if junction is None else np.asarray(junction)[first:first+60]
    s, side = project(line, at, state['x'], state['y'])
    v = state['kmh']/3.6
    yaw = np.unwrap(np.arctan2(*np.diff(line, axis=0).T[::-1]))
    middle = .5*(at[1:]+at[:-1])
    bend = np.abs(np.gradient(yaw, middle))
    ahead = []
    for a in state['actors']:
        where, off = project(line, at, a[2], a[3])
        if where > s and abs(off) < WIDE+min(a[7], a[8])+.3 and 0 < where < at[-1]-.1:
            i = min(int(np.searchsorted(at, where)), len(yaw))-1
            ahead.append((where-a[7]-HALF, a[5]*math.cos(yaw[i])+a[6]*math.sin(yaw[i])))
    if state['light'] in ('Red', 'Yellow') and junction is not None:
        stops = at[junction & (at > s+HALF)]
        if len(stops):
            ahead.append((stops[0]-HALF-1., 0.))
    way, pace, t, path = s, v, 0., []
    limit = target_kmh/3.6
    while len(path) < 8:
        look = (middle >= way-3.) & (middle <= way+max(8., 2.*pace))
        slow = min(limit, math.sqrt(SIDEWAYS/max(bend[look].max() if look.any() else 0., 1e-6)))
        pull = ACCEL*(1-(pace/max(slow, .1))**4)
        for where, u in ahead:
            room = where+max(u, 0.)*t-way
            need = GAP+max(0., pace*HEADWAY+pace*(pace-u)/(2*math.sqrt(ACCEL*BRAKE)))
            pull = min(pull, ACCEL*(1-(pace/max(slow, .1))**4-(need/max(room, .1))**2))
        pace = max(0., pace+min(ACCEL, max(-HARDEST, pull))*DT)
        way, t = way+pace*DT, t+DT
        if t >= AT[len(path)]-1e-9:
            path.append((way, pace))
    where = np.array([p[0] for p in path])
    merge = max(8., 2.*v)
    u = np.clip((where-s)/merge, 0, 1)
    off = side*(1-u*u*(3-2*u))
    h = np.interp(where, middle, yaw)
    x = np.interp(where, at, line[:, 0])-off*np.sin(h)
    y = np.interp(where, at, line[:, 1])+off*np.cos(h)
    c, z = math.cos(state['yaw']), math.sin(state['yaw'])
    dx, dy = x-state['x'], y-state['y']
    return np.c_[c*dx+z*dy, c*dy-z*dx, (h-state['yaw']+math.pi) % (2*math.pi)-math.pi]


def pedals(plan, v):
    """Gas, steering and brake that follow the teacher's own plan. Only for recording demonstrations."""
    x = np.r_[0., plan[:, 0]]
    y = np.r_[0., plan[:, 1]]
    want = math.hypot(x[2]-x[1], y[2]-y[1])/.5
    miss = want-v
    # Holding a speed takes gas .049 per m/s up to .44 on this car, one more m/s2 takes .2.
    pull = min(.44, .049*v)+.3*miss
    gas = min(1., pull) if pull > 0 and want > .2 else 0.
    brake = 0. if gas else min(1., max(.3, -.5*pull) if want <= .2 else -.5*pull)
    far = np.hypot(x, y)
    look = max(4., .6*v+2.)
    if far[-1] < 1.:
        return gas, 0., brake
    i = min(int(np.searchsorted(far, look)), 8)
    u = 1. if far[i] <= look else (look-far[i-1])/max(far[i]-far[i-1], 1e-6)
    px, py = x[i-1]+u*(x[i]-x[i-1]), y[i-1]+u*(y[i]-y[i-1])
    steer = math.atan2(2*2.85*py, px*px+py*py)/math.radians(70)
    return gas, max(-1., min(1., steer)), brake


def disturb(n, seed, v, gas, steer, brake):
    """Pedals of a recovery drive at tick `n`: a push to one side every four seconds, a stop every ten.

    The push gets weaker with speed, so that the car leaves the centre but not the lane. The label of the
    picture stays the teacher's way back, because it is made from where the car really is.
    """
    if n < 40:
        return gas, steer, brake
    if (n+17*seed) % 200 < 70:
        return 0., steer, .5
    turn, at = divmod(n+29*seed, 80)
    if at < 12:
        side = 1. if (turn*7+seed*5) % 4 < 2 else -1.
        steer = max(-1., min(1., steer+side*min(.14, 4.5/max(v, 3.)**2)))
    return gas, steer, brake
