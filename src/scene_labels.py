"""What was really there, from the recorded motion of every actor. Referee data, no driving module reads it."""
import numpy as np

AHEAD, HALF_LANE, STILL = 40., 1.75, .5
LIGHT = {'Red': 'red', 'Yellow': 'amber', 'Green': 'green'}


def along(lane, x, y):
    """Distance along the lane centre and unsigned offset from it."""
    p = np.array([x, y])
    a, b = lane[:-1, :2], lane[1:, :2]
    d = b-a
    size = np.maximum((d**2).sum(1), 1e-9)
    u = np.clip(((p-a)*d).sum(1)/size, 0, 1)
    gap = np.hypot(*(p-a-u[:, None]*d).T)
    i = int(gap.argmin())
    return float(np.hypot(*d.T)[:i].sum()+u[i]*np.sqrt(size[i])), float(gap[i])


def label(ego, actors, tags, lane, light):
    """`ego` is time x row, `actors` time x actor x row. A row is id, x, y, heading, z, vx, vy, half sizes."""
    lead, near, walk, cars = 'absent', AHEAD, 'absent', 0
    for k, tag in enumerate(tags):
        a = actors[:, k]
        vehicle = str(tag).startswith('vehicle')
        cars += vehicle
        s, gap = along(lane, a[0, 1], a[0, 2])
        if not 0 < s < AHEAD:
            continue
        if vehicle:
            if gap < HALF_LANE and s < near:
                near = s
                # The recorder holds every sixth vehicle on its hand brake until it releases it.
                still = np.hypot(a[:, 5], a[:, 6]).max() < STILL
                lead = 'moving' if np.hypot(*a[0, 5:7]) >= STILL else 'parked' if still and (cars-1) % 6 == 0 else 'waiting'
        elif gap < HALF_LANE:
            walk = 'crossing'
        elif walk == 'absent' and min(along(lane, r[1], r[2])[1] for r in a[1:]) < HALF_LANE:
            walk = 'approaching'
    return dict(lead=lead, pedestrian=walk, signal=LIGHT.get(light, 'irrelevant'),
                stop=bool(np.hypot(ego[:, 5], ego[:, 6]).min() < STILL))
