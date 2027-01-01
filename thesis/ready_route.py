"""Turn words of a route for a ready driving model. Uses the route and which of its points lie in a junction, nothing else."""
import math

import numpy as np

TURN = math.radians(30)


def words(xy, junction):
    """One word per point. Inside a junction it follows from the heading before and after it. Right is positive."""
    xy, out = np.asarray(xy, float), ['LANEFOLLOW']*len(xy)
    d = np.diff(xy, axis=0)
    yaw = np.arctan2(d[:, 1], d[:, 0])
    i = 0
    while i < len(xy):
        if not junction[i]:
            i += 1
            continue
        k = i
        while k < len(xy) and junction[k]:
            k += 1
        a, b = yaw[max(0, i-1)], yaw[min(k, len(yaw)-1)]
        turn = (b-a+math.pi) % (2*math.pi)-math.pi
        out[i:k] = ['RIGHT' if turn > TURN else 'LEFT' if turn < -TURN else 'STRAIGHT']*(k-i)
        i = k
    return out
