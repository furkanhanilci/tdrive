"""Ego acceleration as the learned planners know it."""

WINDOW=10
DT=.05


def acceleration(velocities):
    """Velocity change over the last half second, world axes.

    Raw simulator acceleration reaches 12 m/s2 at gear changes and touch-down. The
    training logs never exceed 2.83 and match a half-second velocity slope within
    0.19 m/s2. Flow scales its whole four-second speed plan with this one sample.
    """
    last=velocities[-1]
    n=min(WINDOW,len(velocities)-1)
    if not n:return [0.,0.]
    first=velocities[-1-n]
    return [(b-a)/(n*DT) for a,b in zip(first,last)]
