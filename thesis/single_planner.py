"""One frozen planner instead of the three families and M11. Same interface, same screens, no other source."""
import hashlib

import numpy as np

PLANNERS = ('flow', 'dit', 'geo')


def planner_of(arm):
    """Planner of a thesis arm, None for every AETHRA arm."""
    if not arm.startswith('thesis_'):
        return None
    name = arm.split('_')[1]
    if name not in PLANNERS:
        raise ValueError(arm)
    return name


def common_command(navigation):
    """Both frozen planners read the turn as words. Every arm gives them the same ones, so no arm hides language there."""
    return dict(navigation, maneuver='straight')


class Single:
    def __init__(self, name):
        if name not in PLANNERS:
            raise ValueError(name)
        self.name, self.step, self.last, self.world_veto = name, 0, -1, []

    def select(self, packets, generation, now_ms, v, tracks, feedback, valid, guardian, world=None, **_):
        """First candidate that passes. A frozen pool is almost one path, its first sample is the noise-free one."""
        if generation <= self.last:
            raise ValueError('duplicate decision')
        if set(packets) != {self.name}:
            raise ValueError('foreign planner')
        pool = np.asarray(packets[self.name][1], float)
        if pool.ndim != 3 or pool.shape[1:] != (8, 3) or not np.isfinite(pool).all():
            raise ValueError('invalid pool')
        self.last = generation
        events = []
        for i, path in enumerate(pool):
            accept = bool(valid(path)) and bool(guardian(path, path.copy()))
            digest = hashlib.sha256(f'{generation}-{self.name}-{i}-'.encode()+path.astype('<f8').tobytes()).hexdigest()
            events.append(dict(source=self.name, index=i, accepted=accept, receipt=digest))
            if accept:
                self.step += 1
                return path, events
        return None, events
