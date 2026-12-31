"""M12: bounded trajectory residuals for src/taudrive/policy/residual.py.

Units are seconds, metres, radians and SI derivatives. Actions are ordered
(speed, lateral) at each of four equally spaced noninitial knots.
The injected Gaussian head receives the M11 context and candidate embedding.
"""
from bisect import bisect_right
from dataclasses import dataclass
from math import atan2, cos, exp, fsum, hypot, isfinite, log, log1p, pi, sin, sqrt, tanh
from typing import Callable


def _finite(x):
    if type(x) not in (int, float) or not isfinite(x):
        raise ValueError('finite numeric value required')
    return float(x)


def _vector(values):
    result = tuple(_finite(x) for x in values)
    if len(result) != 8:
        raise ValueError('expected eight Gaussian components')
    return result


@dataclass(frozen=True)
class Pose:
    t: float
    x: float
    y: float
    speed: float
    heading: float
    acceleration: float = 0.0
    curvature: float = 0.0
    jerk: float = 0.0
    yaw_rate: float = 0.0

    def __post_init__(self):
        for name in self.__dataclass_fields__:
            _finite(getattr(self, name))


@dataclass(frozen=True)
class Candidate:
    selection: object
    path: tuple[Pose, ...]
    embedding: tuple = ()


@dataclass(frozen=True)
class Latent:
    # head(context, embedding) returns diagonal Gaussian means and log stds.
    head: Callable
    # draw() returns one independent standard normal variate.
    draw: Callable[[], float]


@dataclass(frozen=True)
class Bounds:
    speed: float
    lateral: float
    subdivisions: int = 8
    min_speed: float = 0.0
    max_speed: float | None = None
    max_acceleration: float | None = None
    max_curvature: float | None = None
    max_jerk: float | None = None
    send: Callable | None = None

    def __post_init__(self):
        if min(_finite(self.speed), _finite(self.lateral)) <= 0:
            raise ValueError('channel scales must be positive')
        if type(self.subdivisions) is not int or self.subdivisions < 2:
            raise ValueError('at least two subdivisions per knot interval required')
        if _finite(self.min_speed) < 0:
            raise ValueError('reverse motion is unsupported')
        if self.max_speed is not None and _finite(self.max_speed) < self.min_speed:
            raise ValueError('invalid speed interval')
        for limit in (self.max_acceleration, self.max_curvature, self.max_jerk):
            if limit is not None and _finite(limit) < 0:
                raise ValueError('negative derivative limit')
        if self.send is not None and not callable(self.send):
            raise ValueError('invalid M13 consumer')


@dataclass(frozen=True)
class CheckSample:
    pose: Pose
    speed_offset: float
    lateral_offset: float
    arc_length: float
    violations: tuple[str, ...]


@dataclass(frozen=True)
class PolicyProposal:
    selection: object
    raw_path: tuple[Pose, ...]
    refined_path: tuple[Pose, ...]
    raw_sample: tuple[float, ...]
    action: tuple[float, ...]
    log_jacobian: float
    residual_logp: float
    logp: float
    metadata: object
    samples: tuple[CheckSample, ...]
    destination: str = 'M13'

    @property
    def feasible(self):
        return not any(s.violations for s in self.samples)

    @property
    def corrected_path(self):
        return self.refined_path


@dataclass(frozen=True)
class Profile:
    action: tuple[float, ...]
    start: float
    end: float

    def __post_init__(self):
        object.__setattr__(self, 'action', _vector(self.action))
        if _finite(self.end) <= _finite(self.start):
            raise ValueError('positive trajectory duration required')

    def evaluate(self, t):
        """Return speed and lateral offsets followed by their time derivatives.

        Cubic smoothstep is a convex interpolation on each interval. Its
        derivative vanishes at each knot, including the initial zero knot.
        """
        t = _finite(t)
        if not self.start <= t <= self.end:
            raise ValueError('time outside profile')
        width = (self.end - self.start) / 4.0
        u = min(4.0, max(0.0, (t - self.start) / width))
        k = min(3, int(u))
        z = u - k
        w = min(1.0, max(0.0, z * z * (3.0 - 2.0 * z)))
        dw = 6.0 * z * (1.0 - z) / width
        a = self.action[2*k-2:2*k] if k else (0.0, 0.0)
        b = self.action[2*k:2*k+2]
        values = tuple(min(max(x, y), max(min(x, y), (1-w)*x + w*y))
                       for x, y in zip(a, b))
        return values + tuple((y-x)*dw for x, y in zip(a, b))


def _sample(selected, latent, bounds):
    means, log_stds = latent.head(tuple(selected.selection.context),
                                  tuple(selected.embedding))
    means, log_stds = _vector(means), _vector(log_stds)
    raw, action, jac, density = [], [], [], []
    for i, (mean, log_std) in enumerate(zip(means, log_stds)):
        noise = _finite(latent.draw())
        try:
            std = exp(log_std)
        except OverflowError as exc:
            raise ValueError('unrepresentable Gaussian scale') from exc
        if std == 0.0:
            raise ValueError('underflowed Gaussian scale')
        x = _finite(mean + std * noise)
        scale = bounds.speed if i % 2 == 0 else bounds.lateral
        raw.append(x)
        action.append(scale * tanh(x))
        # log(sech(x)**2), evaluated without subtracting saturated tanh values.
        ax = abs(x)
        jac.append(log(scale) + 2.0 * (log(2.0) - ax - log1p(exp(-2.0*ax))))
        density.append(-0.5 * noise * noise - log_std - 0.5 * log(2.0*pi))
    log_j = _finite(fsum(jac))
    return tuple(raw), tuple(action), log_j, _finite(fsum(density) - log_j)


def _angle(x):
    return atan2(sin(x), cos(x))


def _segment(grid, x):
    i = min(len(grid)-2, max(0, bisect_right(grid, x)-1))
    return i, (x-grid[i]) / (grid[i+1]-grid[i])


def _mix(a, b, w):
    return a + w * (b-a)


def _reference(path, times, t):
    i, w = _segment(times, t)
    a, b = path[i], path[i+1]
    return Pose(t, _mix(a.x, b.x, w), _mix(a.y, b.y, w),
                _mix(a.speed, b.speed, w), a.heading + w*_angle(b.heading-a.heading),
                _mix(a.acceleration, b.acceleration, w),
                _mix(a.curvature, b.curvature, w), _mix(a.jerk, b.jerk, w),
                _mix(a.yaw_rate, b.yaw_rate, w))


def _geometry(path):
    points, distances = [path[0]], [0.0]
    for p in path[1:]:
        d = hypot(p.x-points[-1].x, p.y-points[-1].y)
        if d > 0.0:
            points.append(p)
            distances.append(_finite(distances[-1]+d))
    return points, distances


def _at_distance(points, distances, s):
    if s < 0.0 or s > distances[-1] or len(points) == 1:
        i = 0 if s < 0.0 else -1
        p = points[i]
        delta = s-distances[i]
        return p.x + delta*cos(p.heading), p.y + delta*sin(p.heading), p.heading
    i, w = _segment(distances, s)
    a, b = points[i], points[i+1]
    return (_mix(a.x, b.x, w), _mix(a.y, b.y, w),
            a.heading + w*_angle(b.heading-a.heading))


def _grid(times, path, profile, subdivisions):
    start, end = times[0], times[-1]
    width = (end-start)/4.0
    grid = set(times)
    grid.update(start + width*(i/subdivisions) for i in range(4*subdivisions))
    grid.add(end)
    # In addition to uniform interior sampling, include every stationary
    # point of piecewise-linear reference speed plus cubic residual speed.
    knots = [start + k*width for k in range(4)] + [end]
    breaks = sorted(set(times).union(knots))
    for a, b in zip(breaks, breaks[1:]):
        mid = (a+b)/2.0
        i, _ = _segment(times, mid)
        slope = (path[i+1].speed-path[i].speed)/(times[i+1]-times[i])
        k = min(3, max(0, bisect_right(knots, mid)-1))
        left = profile.action[2*k-2] if k else 0.0
        delta = profile.action[2*k]-left
        if delta:
            disc = 1.0 + 4.0*slope*width/(6.0*delta)
            if 0.0 <= disc <= 1.0:
                for sign in (-1, 1):
                    t = knots[k] + width*(1.0 + sign*sqrt(disc))/2.0
                    if a < t < b:
                        grid.add(t)
        grid.add(mid)
    return sorted(t for t in grid if start <= t <= end)


def _derivative(values, times):
    result = []
    for i in range(len(times)):
        lo, hi = max(0, i-1), min(len(times)-1, i+1)
        result.append((values[hi]-values[lo])/(times[hi]-times[lo]))
    return result


def _violations(pose, dv, offset, s, length, bounds, changed):
    errors = []
    if abs(dv) > bounds.speed:
        errors.append('SPEED_OFFSET')
    if abs(offset) > bounds.lateral:
        errors.append('LATERAL_OFFSET')
    if pose.speed < bounds.min_speed or (bounds.max_speed is not None and
                                         pose.speed > bounds.max_speed):
        errors.append('SPEED')
    for name in ('acceleration', 'curvature', 'jerk'):
        limit = getattr(bounds, 'max_' + name)
        if limit is not None and abs(getattr(pose, name)) > limit:
            errors.append(name.upper())
    if changed and (s < -1e-9 or s > length + 1e-9):
        errors.append('REFERENCE_RANGE')
    return tuple(errors)


def refine(selected, latent, bounds):
    """Build a proposal and synchronously deliver it to an injected M13 sink.

    selected wraps an M11 Selection and its corresponding raw candidate.
    The joint log probability includes the M11 categorical selection.
    Out-of-range geometry is tangent-extrapolated and flagged for M13.
    """
    selection = selected.selection
    if selection.index is None or selection.logp is None:
        raise ValueError('M11 supplied no selected candidate')
    selection_logp = _finite(selection.logp)
    metadata = selection.metadata
    for field in ('run_id', 'split', 'source_version', 'tolerances'):
        if not getattr(metadata, field, None):
            raise ValueError('missing provenance: ' + field)
    path = tuple(selected.path)
    if len(path) < 2 or any(not isinstance(p, Pose) for p in path):
        raise ValueError('at least two Pose records required')
    times = tuple(p.t for p in path)
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError('times must strictly increase')
    if any(p.speed < 0.0 for p in path):
        raise ValueError('negative reference speed')
    raw, action, log_j, residual_logp = _sample(selected, latent, bounds)
    profile = Profile(action, times[0], times[-1])
    grid = _grid(times, path, profile, bounds.subdivisions)
    points, distances = _geometry(path)
    changed = any(action)
    speed_changed = any(action[::2])
    refs = [_reference(path, times, t) for t in grid]
    offsets = [profile.evaluate(t) for t in grid]
    speeds = [p.speed + o[0] for p, o in zip(refs, offsets)]
    arcs = [0.0]
    for i in range(1, len(grid)):
        a, b = grid[i-1], grid[i]
        mid = (a+b)/2.0
        vm = _reference(path, times, mid).speed + profile.evaluate(mid)[0]
        # Simpson integration is exact for each cubic piece in real arithmetic.
        arcs.append(_finite(arcs[-1] + (b-a)*(speeds[i-1]+4*vm+speeds[i])/6.0))
    if changed:
        xs, ys = [], []
        for ref, s, (_, lateral, _, _) in zip(refs, arcs, offsets):
            if speed_changed:
                x, y, heading = _at_distance(points, distances, s)
            else:
                x, y, heading = ref.x, ref.y, ref.heading
            xs.append(x-lateral*sin(heading))
            ys.append(y+lateral*cos(heading))
        dx, dy = _derivative(xs, grid), _derivative(ys, grid)
        headings = [path[0].heading]
        for i in range(1, len(grid)):
            angle = atan2(dy[i], dx[i]) if hypot(dx[i], dy[i]) > 1e-12 else refs[i].heading
            headings.append(headings[-1] + _angle(angle-headings[-1]))
        yaw = _derivative(headings, grid)
        acceleration = []
        for t, off in zip(grid, offsets):
            i, _ = _segment(times, t)
            acceleration.append((path[i+1].speed-path[i].speed)/(times[i+1]-times[i]) + off[2])
        jerk = _derivative(acceleration, grid)
        poses = []
        for i, t in enumerate(grid):
            magnitude = hypot(dx[i], dy[i])
            curvature = yaw[i]/magnitude if magnitude > 1e-12 else 0.0
            poses.append(Pose(t, xs[i], ys[i], speeds[i], _angle(headings[i]),
                              acceleration[i], curvature, jerk[i], yaw[i]))
        by_time = {p.t: p for p in poses}
        refined = tuple(by_time[t] for t in times)
    else:
        # Preserve all original fields exactly, including supplied derivatives.
        refined = path
        originals = {p.t: p for p in path}
        poses = [originals.get(p.t, p) for p in refs]
    checks = tuple(CheckSample(p, off[0], off[1], s,
                    _violations(p, off[0], off[1], s, distances[-1], bounds, speed_changed))
                   for p, off, s in zip(poses, offsets, arcs))
    proposal = PolicyProposal(selection, path, refined, raw, action, log_j,
                              residual_logp, _finite(selection_logp+residual_logp),
                              metadata, checks)
    if bounds.send is not None:
        bounds.send(proposal)
    return proposal
