"""M13 physical reference supervisor. Python 3.10, standard library only.

Path samples are (absolute_ns, world_x_m, world_y_m, world_yaw_rad).
Scene modes use M10 decision-time ego coordinates. The injected road_margin
returns signed metres to the road boundary for a point in that same frame.
Positive means inside. It must be a 1-Lipschitz signed distance function.
Motion between knots uses linear position and shortest-angle interpolation.
"""
from bisect import bisect_right
from dataclasses import dataclass, field
from math import atan2, ceil, cos, hypot, isfinite, pi, sin
from typing import Callable, Optional
from uuid import uuid4


@dataclass(frozen=True)
class Path:
    path_id: str
    samples: tuple
    parent_id: Optional[str] = None


@dataclass(frozen=True)
class Proposal:
    corrected: Optional[Path] = None
    original: Optional[Path] = None


@dataclass(frozen=True)
class Limits:
    length: float = 4.5
    width: float = 1.8
    max_speed: float = 35.0
    max_curvature: float = 0.2
    max_acceleration: float = 6.0
    max_lateral_acceleration: float = 5.0
    max_heading_error: float = 0.35
    start_position: float = 0.5
    start_heading: float = 0.15
    start_speed: float = 2.0
    min_clearance: float = 0.0
    min_horizon_ns: int = 1000000000
    step_ns: int = 50000000
    resolution_ns: int = 1000000
    road_spacing: float = 0.2


@dataclass(frozen=True)
class Snapshot:
    decision_ns: int
    ego_pose: tuple
    ego_speed: float
    evidence: object
    road_margin: Callable
    limits: Limits = field(default_factory=Limits)
    evidence_adapter: Callable = lambda evidence: evidence
    independent: Optional[Callable] = None
    new_id: Callable = lambda: uuid4().hex
    notify_m22: Optional[Callable] = None
    audit: Optional[Callable] = None


@dataclass(frozen=True)
class Attempt:
    source: str
    path_id: Optional[str]
    parent_id: Optional[str]
    reason: Optional[str]
    first_violation_ns: Optional[int]
    actor: Optional[tuple] = None

    @property
    def accepted(self):
        return self.reason is None


@dataclass(frozen=True)
class AcceptedReference:
    accepted: bool
    reference_id: Optional[str]
    path: Optional[Path]
    source: Optional[str]
    attempts: tuple
    provenance: tuple
    failure: Optional[str] = None

    @property
    def first_violation_ns(self):
        return next((a.first_violation_ns for a in self.attempts
                     if a.first_violation_ns is not None), None)


class _Violation(Exception):
    def __init__(self, reason, time_ns, actor=None):
        super().__init__(reason)
        self.reason = reason
        self.time_ns = time_ns
        self.actor = actor


def _number(value):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError('finite number required')
    return float(value)


def _time(value):
    if type(value) is not int or value < 0:
        raise ValueError('invalid timestamp')
    return value


def _angle(value):
    return atan2(sin(value), cos(value))


def _samples(rows):
    result = []
    for t, x, y, a in rows:
        t = _time(t)
        if result and t <= result[-1][0]:
            raise ValueError('timestamps must increase')
        result.append((t, _number(x), _number(y), _angle(_number(a))))
    if len(result) < 2:
        raise ValueError('insufficient samples')
    return tuple(result)


def _at(rows, t):
    if not rows[0][0] <= t <= rows[-1][0]:
        raise ValueError('unsupported time')
    i = min(len(rows) - 2, bisect_right(rows, t, key=lambda row: row[0]) - 1)
    t0, x, y, a = rows[i]
    t1, u, v, b = rows[i + 1]
    f = (t - t0) / (t1 - t0)
    return (x + f * (u - x), y + f * (v - y),
            _angle(a + f * _angle(b - a)))


def _local(rows, pose, now):
    x0, y0, a0 = map(_number, pose)
    c, s = cos(a0), sin(a0)
    result = []
    for t, x, y, a in ((now, *_at(rows, now)),) + tuple(r for r in rows if r[0] > now):
        dx, dy = x - x0, y - y0
        result.append((t, _number(dx*c + dy*s), _number(dy*c - dx*s), _angle(a-a0)))
    return tuple(result)


def _axes(pose):
    c, s = cos(pose[2]), sin(pose[2])
    return ((c, s), (-s, c))


def _gap(p, size, q, other):
    # A positive separating-axis gap is a lower bound on Euclidean clearance.
    a, b = _axes(p), _axes(q)
    dx, dy = q[0]-p[0], q[1]-p[1]
    def radius(axes, dims, x, y):
        return sum(d * abs(x*u + y*v) / 2 for (u, v), d in zip(axes, dims))
    return max(abs(dx*x + dy*y) - radius(a, size, x, y) - radius(b, other, x, y)
               for x, y in a + b)


def _motion(p, q, size):
    return hypot(p[0]-q[0], p[1]-q[1]) + hypot(*size)*abs(_angle(p[2]-q[2]))/2


def _road(pose, limits, margin):
    # Tile the entire footprint. Each tile is enclosed in a disk, so this
    # also covers nonconvex boundaries and holes between the corners.
    nx = ceil(limits.length / limits.road_spacing)
    ny = ceil(limits.width / limits.road_spacing)
    dx, dy = limits.length/nx, limits.width/ny
    radius = hypot(dx, dy)/2
    x, y, a = pose
    c, s = cos(a), sin(a)
    best = float('inf')
    for i in range(nx):
        u = (i + 0.5)*dx - limits.length/2
        for j in range(ny):
            v = (j + 0.5)*dy - limits.width/2
            best = min(best, _number(margin(x + c*u - s*v, y + s*u + c*v)) - radius)
    return best


def _prepare(snapshot, scene):
    now = _time(snapshot.decision_ns)
    limits = snapshot.limits
    if scene.valid is not True or _time(scene.decision_ns) != now:
        raise ValueError('stale evidence')
    if not all(isinstance(v, str) and v for v in (scene.run_id, scene.split, scene.source_version)):
        raise ValueError('missing provenance')
    if min(_number(scene.atol), _number(scene.rtol), _number(snapshot.ego_speed)) < 0:
        raise ValueError('negative tolerance or speed')
    x, y, a = map(_number, snapshot.ego_pose)
    for name, value in vars(limits).items():
        if name.endswith('_ns'):
            if _time(value) == 0:
                raise ValueError('positive duration required')
        elif _number(value) < 0:
            raise ValueError('negative limit')
    if min(limits.length, limits.width, limits.road_spacing) <= 0:
        raise ValueError('invalid geometry')
    if limits.resolution_ns > limits.step_ns or limits.max_heading_error > pi:
        raise ValueError('invalid checking limits')
    modes = []
    for mode in scene.modes:
        if mode.valid is not True:
            raise ValueError('invalid mode')
        rows = _samples(mode.samples)
        size = (_number(mode.length), _number(mode.width))
        uncertainty = _number(mode.uncertainty_m)
        if min(size) <= 0 or uncertainty < 0 or not rows[0][0] <= now <= rows[-1][0]:
            raise ValueError('unsupported mode')
        end = rows[-1][0]
        if mode.remaining_ns is not None:
            end = min(end, now + _time(mode.remaining_ns))
        modes.append((rows, size, uncertainty, end, (mode.track_id, mode.mode_id)))
    return tuple(modes)


def _check(path, snapshot, scene, modes):
    now, limits = snapshot.decision_ns, snapshot.limits
    raw = _samples(path.samples)
    if not raw[0][0] <= now < raw[-1][0]:
        raise _Violation('start_unsupported', now)
    rows = _local(raw, snapshot.ego_pose, now)
    end = rows[-1][0]
    if end - now < limits.min_horizon_ns:
        raise _Violation('short_horizon', now)
    def exceeds(value, bound):
        return _number(value) > bound + scene.atol + scene.rtol*abs(bound)
    _, x, y, yaw = rows[0]
    if exceeds(hypot(x, y), limits.start_position) or exceeds(abs(yaw), limits.start_heading):
        raise _Violation('start_discontinuity', now)
    size = (limits.length, limits.width)
    support = min([end] + [m[3] for m in modes])
    knots = {now, support}
    knots.update(t for t, *_ in rows if now < t < support)
    for samples, *_ in modes:
        knots.update(t for t, *_ in samples if now < t < support)
    knots.update(range(now, support, limits.step_ns))
    knots = sorted(knots)
    road_cache = {}

    def road(t):
        if t not in road_cache:
            road_cache[t] = _road(_at(rows, t), limits, snapshot.road_margin)
        return road_cache[t]

    def geometry(left, right):
        # No path or actor knot lies strictly inside this interval. Bound
        # all footprint motion from its midpoint, refining uncertain spans.
        mid = (left + right)//2
        p = _at(rows, mid)
        movement = max(_motion(p, _at(rows, t), size) for t in (left, right))
        issue = None
        if road(mid) <= movement:
            issue = ('road_boundary', None)
        for samples, dims, uncertainty, _, actor in modes:
            q = _at(samples, mid)
            motion = max(_motion(q, _at(samples, t), dims) for t in (left, right))
            if _gap(p, size, q, dims) <= limits.min_clearance + uncertainty + movement + motion:
                issue = ('collision_or_clearance', actor)
                break
        if issue is None:
            return
        if right - left <= limits.resolution_ns:
            # Conservative lower endpoint of the first uncertified interval.
            raise _Violation(issue[0], left, issue[1])
        geometry(left, mid)
        geometry(mid, right)

    previous = None
    segment = 0
    for left, right in zip(knots, knots[1:]):
        while rows[segment + 1][0] <= left:
            segment += 1
        t0, x0, y0, a0 = rows[segment]
        t1, x1, y1, a1 = rows[segment + 1]
        dt = (t1-t0)*1e-9
        vx, vy = (x1-x0)/dt, (y1-y0)/dt
        speed = hypot(vx, vy)
        omega = _angle(a1-a0)/dt
        if left == now and exceeds(abs(speed-snapshot.ego_speed), limits.start_speed):
            raise _Violation('start_speed', left)
        if exceeds(speed, limits.max_speed):
            raise _Violation('speed', left)
        if speed <= 1e-9:
            if abs(omega) > 1e-9:
                raise _Violation('rotation_at_rest', left)
        else:
            direction = atan2(vy, vx)
            if exceeds(abs(_angle(direction-_at(rows, left)[2])), limits.max_heading_error):
                raise _Violation('heading', left)
            if exceeds(abs(omega)/speed, limits.max_curvature):
                raise _Violation('curvature', left)
            if exceeds(abs(omega)*speed, limits.max_lateral_acceleration):
                raise _Violation('lateral_acceleration', left)
        if left == t0 and previous is not None:
            px, py, duration = previous
            span = (duration + dt)/2
            ax, ay = (vx-px)/span, (vy-py)/span
            if exceeds(hypot(ax, ay), limits.max_acceleration):
                raise _Violation('acceleration', left)
            if exceeds(abs(-sin(a0)*ax + cos(a0)*ay), limits.max_lateral_acceleration):
                raise _Violation('lateral_acceleration', left)
            mean_speed = (hypot(px, py) + speed)/2
            if min(hypot(px, py), speed) > 1e-9:
                turn = abs(_angle(atan2(vy, vx)-atan2(py, px)))
                if exceeds(turn/(span*mean_speed), limits.max_curvature):
                    raise _Violation('curvature', left)
        previous = (vx, vy, dt)
        geometry(left, right)
        if speed > 1e-9 and exceeds(abs(_angle(direction-_at(rows, right)[2])), limits.max_heading_error):
            raise _Violation('heading', right)
    if support < end:
        raise _Violation('prediction_horizon', support)
    return Path(path.path_id, rows, path.parent_id)


def check_reference(proposal, pool, snapshot):
    """Check ordered alternatives against one frozen evidence conversion.

    Successful paths are expressed in current ego coordinates. Failure is
    explicit even when no M22 callback is installed. Audit receives the same
    immutable result returned to the caller. No solver is invoked.
    """
    attempts = []
    now = snapshot.decision_ns
    provenance = (None, None, None, None, None, now)

    def finish(path=None, source=None, failure=None):
        reference_id = snapshot.new_id() if path is not None else None
        if path is not None and (not isinstance(reference_id, str) or not reference_id):
            raise ValueError('new_id must supply a fresh nonempty string')
        result = AcceptedReference(path is not None, reference_id, path, source,
                                   tuple(attempts), provenance, failure)
        if snapshot.audit is not None:
            snapshot.audit(result)
        if not result.accepted and snapshot.notify_m22 is not None:
            snapshot.notify_m22(result)
        return result

    try:
        scene = snapshot.evidence_adapter(snapshot.evidence)
        provenance = (scene.run_id, scene.split, scene.source_version,
                      scene.atol, scene.rtol, now)
        modes = _prepare(snapshot, scene)
    except (AttributeError, TypeError, ValueError, ArithmeticError):
        attempts.append(Attempt('snapshot', None, None, 'invalid_evidence_or_limits', now))
        return finish(failure='M22_INVALID_SNAPSHOT')

    alternatives = tuple(pool) if pool is not None else ()
    def candidates():
        yield 'corrected', proposal.corrected
        yield 'original', proposal.original
        for candidate in alternatives:
            yield 'alternative', candidate
        if not alternatives and snapshot.independent is not None:
            yield 'independent', snapshot.independent(snapshot)

    for source, candidate in candidates():
        if candidate is None:
            continue
        key = getattr(candidate, 'path_id', None)
        parent = getattr(candidate, 'parent_id', None)
        try:
            if not isinstance(key, str) or not key:
                raise ValueError('missing path identity')
            checked = _check(candidate, snapshot, scene, modes)
        except _Violation as exc:
            attempts.append(Attempt(source, key, parent, exc.reason, exc.time_ns, exc.actor))
        except (AttributeError, TypeError, ValueError, ArithmeticError):
            attempts.append(Attempt(source, key, parent, 'invalid_path_or_geometry', now))
        else:
            attempts.append(Attempt(source, key, parent, None, None))
            return finish(checked, source)
    return finish(failure='M22_NO_FEASIBLE_REFERENCE')
