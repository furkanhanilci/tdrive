"""M10: control-aware candidate scoring in decision-time ego coordinates.

The injected evidence adapter converts M23 output into Scene. Mode samples
are (absolute_ns, x_m, y_m, yaw_rad). Route points are (x_m, y_m).
Training scales are (mean, positive standard deviation) pairs. The optional
solver is used exclusively by offline evaluation, never by score().
Geometry and collision times are sampled on the canonical time grid.
"""
from bisect import bisect_left
from dataclasses import dataclass, field, replace
from math import atan2, cos, hypot, isfinite, sin, sqrt
from types import MappingProxyType
from typing import Callable, Mapping, Optional


UNITS = MappingProxyType({
    'progress': 'm', 'route_deviation': 'm', 'clearance': 'm',
    'uncertainty': 'm', 'lateral_acceleration': 'm/s^2',
    'curvature': '1/m', 'jerk': 'm/s^3', 'tracking': 'm',
})
CONTROL = frozenset(('lateral_acceleration', 'curvature', 'jerk', 'tracking'))
DEFAULT_WEIGHTS = MappingProxyType({
    'progress': -1.0, 'route_deviation': 1.0, 'clearance': -1.0,
    'uncertainty': 1.0, 'lateral_acceleration': 1.0,
    'curvature': 1.0, 'jerk': 1.0, 'tracking': 1.0,
})


def _finite(x):
    if type(x) not in (float, int) or not isfinite(x):
        raise ValueError('finite numeric value required')
    return float(x)


def _positive(x):
    x = _finite(x)
    if x <= 0:
        raise ValueError('positive value required')
    return x


def _ns(x):
    if type(x) is not int or x < 0:
        raise ValueError('nonnegative integer nanoseconds required')
    return x


def _angle(x):
    return atan2(sin(x), cos(x))


def _pose(p):
    x, y, yaw = p
    return _finite(x), _finite(y), _finite(yaw)


def _frozen(d):
    return MappingProxyType(dict(d))


@dataclass(frozen=True)
class Mode:
    track_id: object
    mode_id: object
    samples: tuple
    length: float
    width: float
    uncertainty_m: float
    valid: bool = True
    remaining_ns: Optional[int] = None
    identity: object = None


@dataclass(frozen=True)
class Scene:
    decision_ns: int
    modes: tuple
    run_id: str
    split: str
    source_version: str
    valid: bool = True
    atol: float = 1e-6
    rtol: float = 1e-6


@dataclass(frozen=True)
class Constraints:
    route: tuple
    scales: Mapping
    evidence_adapter: Callable = lambda evidence: evidence
    weights: Mapping = field(default_factory=lambda: DEFAULT_WEIGHTS)
    ego_length: float = 4.5
    ego_width: float = 1.8
    wheelbase: float = 2.7
    max_steer: float = 0.55
    max_steer_rate: float = 0.7
    max_lateral_acceleration: float = 5.0
    max_jerk: float = 12.0
    max_curvature: float = 0.2
    min_clearance: float = 0.0
    clearance_cap: float = 50.0
    use_control: bool = True
    scale_split: str = 'train'
    scale_version: str = 'unspecified'


@dataclass(frozen=True)
class ModeFeature:
    track_id: object
    identity: object
    mode_id: object
    minimum_clearance: Optional[float]
    first_intersection_s: Optional[float]
    supported: bool
    uncertainty_m: Optional[float]


@dataclass(frozen=True)
class FeatureRow:
    key: tuple
    values: Mapping
    invalid: tuple
    modes: tuple
    violations: tuple
    standardized: Mapping
    terms: Mapping
    cost: Optional[float]
    provenance: tuple

    @property
    def feasible(self):
        return not self.violations


@dataclass(frozen=True)
class CandidateFeatures:
    rows: tuple
    units: Mapping
    feasible_mask: tuple
    ranking: tuple
    evidence_provenance: tuple
    scale_version: str
    use_control: bool
    decision_ns: int


@dataclass(frozen=True)
class SolverResult:
    accepted: bool
    cost: Optional[float]
    tracking_deviation_m: Optional[float]
    compute_ns: int
    solved: bool = True


@dataclass(frozen=True)
class BudgetReport:
    requested_k: int
    indices: tuple
    compute_ns: int
    rejection_rate: Optional[float]
    solve_failure_rate: Optional[float]
    mean_absolute_cost_error: Optional[float]
    mean_tracking_deviation_m: Optional[float]
    cost_error_count: int
    tracking_count: int


def _rectangle(pose, length, width):
    x, y, a = pose
    c, s = cos(a), sin(a)
    return tuple((x + u*c - v*s, y + u*s + v*c)
                 for u, v in ((length/2, width/2), (-length/2, width/2),
                              (-length/2, -width/2), (length/2, -width/2)))


def _edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def _project(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    squared = dx*dx + dy*dy
    if not squared:
        raise ValueError('zero length segment')
    t = max(0.0, min(1.0, ((p[0]-a[0])*dx + (p[1]-a[1])*dy)/squared))
    return hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy), t


def _clearance(a, b):
    # Separating axes detect overlap, including edge crossings and contact.
    for poly in (a, b):
        for p, q in _edges(poly):
            nx, ny = p[1]-q[1], q[0]-p[0]
            av = [x*nx + y*ny for x, y in a]
            bv = [x*nx + y*ny for x, y in b]
            if max(av) < min(bv) or max(bv) < min(av):
                return min(_project(v, u, w)[0] for left, right in ((a, b), (b, a))
                           for v in left for u, w in _edges(right))
    return 0.0


def _route_segments(route):
    points = tuple((_finite(x), _finite(y)) for x, y in route)
    if len(points) < 2:
        raise ValueError('route requires at least two points')
    segments = []
    offset = 0.0
    for a, b in zip(points, points[1:]):
        seg_len = hypot(b[0]-a[0], b[1]-a[1])
        if seg_len <= 1e-12:
            continue
        length = _positive(seg_len)
        segments.append((a, b, offset, length))
        offset += length
    if not segments:
        raise ValueError('route requires at least one non-zero segment')
    return tuple(segments)


def _route_position(p, segments):
    choices = []
    for a, b, offset, length in segments:
        distance, fraction = _project(p, a, b)
        choices.append((distance, offset + fraction*length))
    return min(choices)


def _prepare_mode(mode, decision_ns):
    if mode.valid is not True:
        return None
    length, width = _positive(mode.length), _positive(mode.width)
    uncertainty = _finite(mode.uncertainty_m)
    if uncertainty < 0:
        raise ValueError('negative uncertainty')
    samples = tuple((_ns(t), _pose((x, y, a))) for t, x, y, a in mode.samples)
    times = tuple(t for t, _ in samples)
    if not times or any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError('mode times must strictly increase')
    end = times[-1]
    if mode.remaining_ns is not None:
        end = min(end, decision_ns + _ns(mode.remaining_ns))
    return times, samples, end, length, width, uncertainty


def _sample(prepared, t):
    times, samples, end, _, _, _ = prepared
    if t < times[0] or t > end:
        return None
    i = bisect_left(times, t)
    if times[i] == t:
        return samples[i][1]
    left, right = samples[i-1][1], samples[i][1]
    f = (t-times[i-1])/(times[i]-times[i-1])
    return (left[0] + f*(right[0]-left[0]),
            left[1] + f*(right[1]-left[1]),
            left[2] + f*_angle(right[2]-left[2]))


def _mode_feature(mode, prepared, obstacles, ego, times, distance_fn=_clearance):
    distances = []
    first = None
    for t, box, obstacle in zip(times, ego, obstacles):
        if obstacle is None:
            continue
        distance = distance_fn(box, obstacle)
        distances.append(distance)
        if distance == 0 and first is None:
            first = t
    return ModeFeature(mode.track_id, mode.identity, mode.mode_id,
                       min(distances, default=None), first,
                       len(distances) == len(times),
                       prepared[-1] if prepared is not None else None)


def _kinematics(poses, times, cfg):
    # Piecewise constant speed and yaw rate with a rate-limited bicycle rollout.
    from math import tan
    previous = (0.0, 0.0, 0.0)
    last_t = 0.0
    x = y = yaw = steer = 0.0
    curvature = lateral = jerk = 0.0
    errors, velocities, accelerations = [], [], []
    for pose, t in zip(poses, times):
        dt = t-last_t
        dx, dy = pose[0]-previous[0], pose[1]-previous[1]
        distance = hypot(dx, dy)
        turn = _angle(pose[2]-previous[2])
        if distance <= 1e-10 and abs(turn) > 1e-3:
            raise ValueError('rotation without translation')
        k = turn/distance if distance > 1e-10 else 0.0
        speed = distance/dt
        curvature = max(curvature, abs(k))
        lateral = max(lateral, abs(k)*speed*speed)
        velocities.append(((last_t+t)/2, dx/dt, dy/dt))
        demand = max(-cfg.max_steer, min(cfg.max_steer, atan2(cfg.wheelbase*k, 1.0)))
        step = cfg.max_steer_rate*dt
        steer += max(-step, min(step, demand-steer))
        delta = distance*tan(steer)/cfg.wheelbase
        x += distance*cos(yaw + delta/2)
        y += distance*sin(yaw + delta/2)
        yaw += delta
        errors.append((x-pose[0])**2 + (y-pose[1])**2)
        previous, last_t = pose, t
    for a, b in zip(velocities, velocities[1:]):
        dt = b[0]-a[0]
        accelerations.append(((a[0]+b[0])/2, (b[1]-a[1])/dt, (b[2]-a[2])/dt))
    for a, b in zip(accelerations, accelerations[1:]):
        jerk = max(jerk, hypot(b[1]-a[1], b[2]-a[2])/(b[0]-a[0]))
    return dict(curvature=curvature, lateral_acceleration=lateral,
                jerk=jerk if len(accelerations) >= 2 else None,
                tracking=sqrt(sum(errors)/len(errors)))


def _configuration(cfg):
    if cfg.scale_split != 'train':
        raise ValueError('training-only scales required')
    if type(cfg.use_control) is not bool:
        raise ValueError('use_control must be boolean')
    for name in ('ego_length', 'ego_width', 'wheelbase', 'max_steer',
                 'max_steer_rate', 'max_lateral_acceleration', 'max_jerk',
                 'max_curvature', 'clearance_cap'):
        _positive(getattr(cfg, name))
    if cfg.max_steer >= 1.5707963267948966 or _finite(cfg.min_clearance) < 0:
        raise ValueError('invalid vehicle constraint')
    if cfg.clearance_cap <= cfg.min_clearance:
        raise ValueError('clearance cap must exceed minimum clearance')
    if set(cfg.scales) != set(UNITS) or not set(cfg.weights) <= set(UNITS):
        raise ValueError('invalid feature configuration')
    scales = {}
    for name, pair in cfg.scales.items():
        mean, std = pair
        scales[name] = (_finite(mean), _positive(std))
    weights = {name: _finite(cfg.weights.get(name, 0.0)) for name in UNITS}
    return scales, weights, _route_segments(cfg.route)


def _rank(rows):
    return tuple(sorted((i for i, row in enumerate(rows)
                         if row.feasible and row.cost is not None),
                        key=lambda i: (rows[i].cost, i)))


def score(pool, evidence, constraints, *, project_batch=None, distance_fn=_clearance):
    """Extract features without consulting a solver, future labels or evaluator."""
    cfg = constraints
    scales, weights, route = _configuration(cfg)
    scene = cfg.evidence_adapter(evidence)
    if not isinstance(scene, Scene):
        raise TypeError('adapter must return Scene')
    decision = _ns(scene.decision_ns)
    if abs(_finite(pool.t_decision) - decision/1e9) > 1e-9:
        raise ValueError('evidence decision time mismatch')
    if pool.frame != 'ego_forward_left':
        raise ValueError('unexpected candidate frame')
    times = tuple(_finite(t) for t in pool.times_s)
    if not times or times[0] <= 0 or any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError('invalid candidate time grid')
    absolute = tuple(decision + round(t*1e9) for t in times)
    if absolute[0] <= decision or any(a >= b for a, b in zip(absolute, absolute[1:])):
        raise ValueError('time grid below nanosecond resolution')
    provenance = (scene.run_id, scene.split, scene.source_version, scene.atol, scene.rtol)
    if not all(isinstance(v, str) and v.strip() for v in provenance[:3]):
        raise ValueError('missing evidence provenance')
    if min(_finite(scene.atol), _finite(scene.rtol)) < 0:
        raise ValueError('invalid evidence tolerance')
    aligned, seen = [], set()
    for mode in scene.modes:
        key = (mode.track_id, mode.identity, mode.mode_id)
        if key in seen:
            raise ValueError('duplicate motion mode')
        seen.add(key)
        try:
            prepared = _prepare_mode(mode, decision)
        except (ValueError, TypeError, OverflowError):
            prepared = None
        boxes = []
        for t in absolute:
            pose = _sample(prepared, t) if prepared is not None else None
            boxes.append(None if pose is None else _rectangle(pose, prepared[3], prepared[4]))
        aligned.append((mode, prepared, tuple(boxes)))
    origin = _route_position((0.0, 0.0), route)[1]
    rows = []
    for candidate in pool.candidates:
        key = (candidate.producer, candidate.sample_id, candidate.index, candidate.seed)
        prov = (candidate.run_id, candidate.split, candidate.source_version, candidate.tolerances)
        values = dict.fromkeys(UNITS)
        violations, modes = [], ()
        if scene.valid is not True:
            violations.append('invalid_evidence')
        if prov[:2] != provenance[:2]:
            violations.append('provenance_mismatch')
        if (not candidate.valid or len(candidate.poses) != len(times)
                or len(candidate.time_mask) != len(times)
                or not all(candidate.time_mask)):
            violations.append('invalid_candidate')
        else:
            try:
                poses = tuple(_pose(p) for p in candidate.poses)
                route_positions = (project_batch(poses, route) if project_batch else tuple(_route_position(p, route) for p in poses))
                values['progress'] = route_positions[-1][1]-origin
                values['route_deviation'] = sqrt(sum(d*d for d, _ in route_positions)/len(times))
                ego = tuple(_rectangle(p, cfg.ego_length, cfg.ego_width) for p in poses) if aligned else ()
                modes = tuple(_mode_feature(m, p, boxes, ego, times, distance_fn) for m, p, boxes in aligned)
                if any(not m.supported for m in modes):
                    violations.append('unsupported_motion')
                else:
                    values['clearance'] = min((m.minimum_clearance for m in modes),
                                              default=cfg.clearance_cap)
                    values['uncertainty'] = max((m.uncertainty_m for m in modes), default=0.0)
                if any(m.first_intersection_s is not None for m in modes):
                    violations.append('collision')
                if any(m.minimum_clearance is not None and
                       m.minimum_clearance < cfg.min_clearance for m in modes):
                    violations.append('clearance')
                values.update(_kinematics(poses, times, cfg))
                for name in ('curvature', 'lateral_acceleration', 'jerk'):
                    if values[name] is not None and values[name] > getattr(cfg, 'max_' + name):
                        violations.append(name)
            except (TypeError, ValueError, OverflowError, ZeroDivisionError):
                violations.append('invalid_geometry')
        for name, value in values.items():
            if value is not None and not isfinite(value):
                values[name] = None
        invalid = tuple(name for name, value in values.items() if value is None)
        if invalid and not violations:
            violations.append('incomplete_features')
        standardized, terms = {}, {}
        for name, value in values.items():
            if value is None:
                continue
            if name == 'clearance':
                value = min(value, cfg.clearance_cap)
            mean, std = scales[name]
            standardized[name] = _finite((value-mean)/std)
            if cfg.use_control or name not in CONTROL:
                terms[name] = _finite(weights[name]*standardized[name])
        cost = None if invalid else _finite(sum(terms.values()))
        rows.append(FeatureRow(key, _frozen(values), invalid, modes, tuple(violations),
                               _frozen(standardized), _frozen(terms), cost, prov))
    rows = tuple(rows)
    return CandidateFeatures(rows, UNITS, tuple(row.feasible for row in rows),
                             _rank(rows), provenance, cfg.scale_version,
                             cfg.use_control, decision)


def without_control(features):
    """Ablate ranking terms on the same cache, retaining physical exclusions."""
    rows = []
    for row in features.rows:
        terms = {k: v for k, v in row.terms.items() if k not in CONTROL}
        cost = None if row.cost is None else _finite(sum(terms.values()))
        rows.append(replace(row, terms=_frozen(terms), cost=cost))
    rows = tuple(rows)
    return replace(features, rows=rows, ranking=_rank(rows), use_control=False)


def _mean(values):
    return sum(values)/len(values) if values else None


def _report(features, k, cache):
    indices = features.ranking[:k]
    outcomes = [cache[i] for i in indices]
    errors = [abs(features.rows[i].cost-cache[i].cost) for i in indices
              if cache[i].solved and cache[i].cost is not None]
    tracking = [r.tracking_deviation_m for r in outcomes
                if r.solved and r.tracking_deviation_m is not None]
    return BudgetReport(k, indices, sum(r.compute_ns for r in outcomes),
                        _mean([not r.accepted for r in outcomes]),
                        _mean([not r.solved for r in outcomes]),
                        _mean(errors), _mean(tracking), len(errors), len(tracking))


def paired_evaluation(pool, features, solver):
    """Offline comparison with an injected solver(candidate) -> SolverResult.

    Solver costs must use the same objective scale as the approximate costs.
    Each selected candidate is solved once. Per-arm budgets account for all
    selected candidates, while unique_compute_ns counts actual cached work.
    Deltas are ablated minus control-aware, paired by decision and budget.
    """
    if not features.use_control:
        raise ValueError('control-aware cache required')
    if len(pool.candidates) != len(features.rows) or abs(pool.t_decision-features.decision_ns/1e9) > 1e-9:
        raise ValueError('pool/cache mismatch')
    for c, row in zip(pool.candidates, features.rows):
        if ((c.producer, c.sample_id, c.index, c.seed) != row.key or
                (c.run_id, c.split, c.source_version, c.tolerances) != row.provenance):
            raise ValueError('candidate/cache mismatch')
    ablated = without_control(features)
    selected = sorted(set(features.ranking[:6]) | set(ablated.ranking[:6]))
    cache = {}
    for i in selected:
        result = solver(pool.candidates[i])
        if not isinstance(result, SolverResult):
            raise TypeError('solver must return SolverResult')
        _ns(result.compute_ns)
        if type(result.accepted) is not bool or type(result.solved) is not bool:
            raise ValueError('boolean solver status required')
        if result.accepted and not result.solved:
            raise ValueError('unsolved candidate cannot be accepted')
        if result.cost is not None:
            _finite(result.cost)
        if result.tracking_deviation_m is not None and _finite(result.tracking_deviation_m) < 0:
            raise ValueError('negative tracking deviation')
        cache[i] = result
    pairs = {}
    metrics = ('rejection_rate', 'solve_failure_rate', 'mean_absolute_cost_error',
               'mean_tracking_deviation_m', 'compute_ns')
    for k in (1, 3, 6):
        full, reduced = _report(features, k, cache), _report(ablated, k, cache)
        delta = {}
        for metric in metrics:
            a, b = getattr(full, metric), getattr(reduced, metric)
            delta[metric] = None if a is None or b is None else b-a
        pairs[k] = _frozen({'control': full, 'ablated': reduced, 'delta': _frozen(delta)})
    return _frozen({'budgets': _frozen(pairs), 'solver_cache': _frozen(cache),
                    'unique_compute_ns': sum(r.compute_ns for r in cache.values()),
                    'decision_ns': features.decision_ns,
                    'provenance': features.evidence_provenance,
                    'scale_version': features.scale_version})
