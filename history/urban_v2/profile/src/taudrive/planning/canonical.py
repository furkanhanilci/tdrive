"""M09: canonical candidate pool in decision-time ego coordinates.

All timestamps are seconds. pose_at(t) supplies world (x, y, yaw) with
counterclockwise yaw in radians. Wrap a planner result in TimedNative to
supply acquisition and availability times absent from its native schema.
An unwrapped diffusion result is assumed acquired at decision time.
Unspecified availability means available at acquisition. Invalid tensor
entries are NaNs and must be consumed with the accompanying masks.
"""
from bisect import bisect_left
from dataclasses import dataclass
from math import atan2, cos, hypot, isfinite, nan, sin
from typing import Optional


TIMES = tuple(i / 10 for i in range(1, 41))
INVALID = (nan, nan, nan)


@dataclass(frozen=True)
class TimedNative:
    native: object
    source_time: Optional[float] = None
    available_at: Optional[float] = None
    seeds: Optional[tuple] = None


@dataclass(frozen=True)
class Tolerances:
    position: float
    heading: float
    time: float
    relative: float = 0.0


@dataclass(frozen=True)
class Candidate:
    producer: str
    sample_id: str
    index: int
    seed: Optional[int]
    source_time: float
    available_at: float
    run_id: str
    split: str
    source_version: str
    tolerances: Tolerances
    raw_times_s: tuple
    raw_poses: tuple
    poses: tuple
    time_mask: tuple
    remaining_s: float
    missing: bool
    duplicate: bool
    late: bool
    native: object

    @property
    def valid(self):
        return not (self.missing or self.duplicate or self.late) and all(self.time_mask)


@dataclass(frozen=True)
class CandidateSet:
    t_decision: float
    candidates: tuple
    times_s: tuple = TIMES
    frame: str = 'ego_forward_left'

    @property
    def tensor(self):
        return tuple(c.poses for c in self.candidates)

    @property
    def time_mask(self):
        return tuple(c.time_mask for c in self.candidates)

    @property
    def candidate_mask(self):
        return tuple(c.valid for c in self.candidates)

    @property
    def missing_mask(self):
        return tuple(c.missing for c in self.candidates)

    @property
    def duplicate_mask(self):
        return tuple(c.duplicate for c in self.candidates)

    @property
    def late_mask(self):
        return tuple(c.late for c in self.candidates)

    @property
    def remaining_s(self):
        return tuple(c.remaining_s for c in self.candidates)

    @property
    def k(self):
        return len(self.candidates)

    @property
    def actual_k(self):
        return sum(self.candidate_mask)


def _number(value):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError('expected a finite number')
    return float(value)


def _pose(value):
    if not isinstance(value, (tuple, list)) or len(value) != 3:
        raise ValueError('expected an (x, y, yaw) pose')
    return tuple(_number(v) for v in value)


def _angle(value):
    return atan2(sin(value), cos(value))


def _convention(native, flow):
    if not flow:
        if native.frame != 'ego_forward_left':
            raise ValueError('unsupported diffusion frame')
        return (0, 1, 1, 1, 1)
    cfg = native.settings
    axes = tuple(a.strip().lower() for a in cfg.axes)
    directions = {'forward': (0, 1), 'backward': (0, -1),
                  'left': (1, 1), 'right': (1, -1)}
    if len(axes) != 2 or any(a not in directions for a in axes):
        raise ValueError('unsupported flow axes')
    mapped = [directions[a] for a in axes]
    if mapped[0][0] == mapped[1][0]:
        raise ValueError('axes must be perpendicular')
    forward = 0 if mapped[0][0] == 0 else 1
    left = 1 - forward
    heading = cfg.heading_convention.strip().lower()
    signs = {'ccw': 1, 'counterclockwise': 1, 'ccw_rad': 1,
             'cw': -1, 'clockwise': -1, 'cw_rad': -1}
    if heading not in signs:
        raise ValueError('expected forward-referenced CW or CCW radians')
    return forward, left, mapped[forward][1], mapped[left][1], signs[heading]


def _tolerances(cfg, flow):
    if flow:
        values = (cfg.position_tolerance, cfg.heading_tolerance,
                  cfg.time_tolerance, 0.0)
    else:
        values = (cfg.atol, cfg.atol, 1e-9, cfg.rtol)
    values = tuple(_number(v) for v in values)
    if min(values) < 0:
        raise ValueError('negative tolerance')
    return Tolerances(*values)


def _transform(source, decision, poses, convention):
    sx, sy, sh = source
    dx, dy, dh = decision
    fi, li, fs, ls, hs = convention
    offset = _angle(sh - dh)
    ox = cos(dh) * (sx - dx) + sin(dh) * (sy - dy)
    oy = -sin(dh) * (sx - dx) + cos(dh) * (sy - dy)
    c, s = cos(offset), sin(offset)
    result = [(ox, oy, offset)]
    previous = unwrapped = 0.0
    for pose in poses:
        x, y, yaw = fs * pose[fi], ls * pose[li], hs * pose[2]
        unwrapped += _angle(yaw - previous)
        previous = yaw
        result.append(_pose((ox + c * x - s * y,
                             oy + s * x + c * y, offset + unwrapped)))
    return tuple(result)


def _interpolate(times, poses, t, tolerance):
    # Never extend support, even when a configured tolerance is large.
    if t < times[0] or t > times[-1]:
        return None
    i = bisect_left(times, t)
    if times[i] == t:
        return poses[i]
    if i and t - times[i - 1] <= tolerance and t - times[i - 1] <= times[i] - t:
        return poses[i - 1]
    if times[i] - t <= tolerance:
        return poses[i]
    fraction = (t - times[i - 1]) / (times[i] - times[i - 1])
    return _pose(tuple(a + fraction * (b - a)
                       for a, b in zip(poses[i - 1], poses[i])))


def _close(a, b, tol):
    distance = hypot(a[0] - b[0], a[1] - b[1])
    scale = max(hypot(*a[:2]), hypot(*b[:2]))
    return (distance <= tol.position + tol.relative * scale and
            abs(_angle(a[2] - b[2])) <= tol.heading + tol.relative * abs(b[2]))


def _resample(raw_times, raw_poses, source, decision, age, convention, tol):
    if len(raw_times) != len(raw_poses):
        raise ValueError('pose and timestamp counts differ')
    times = (0.0,) + raw_times
    if any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError('source times must be positive and strictly increasing')
    support = _transform(source, decision, raw_poses, convention)
    queries = tuple(age + t for t in TIMES)
    samples = tuple(_interpolate(times, support, q, tol.time) for q in queries)
    # Compare retained native knots with their independently transformed poses.
    for t, expected in zip(times, support):
        i = bisect_left(queries, t)
        for j in (i - 1, i):
            if (0 <= j < len(queries) and samples[j] is not None and
                    abs(queries[j] - t) <= tol.time and
                    not _close(samples[j], expected, tol)):
                raise ValueError('native knot changed during resampling')
    return (tuple(p if p is not None else INVALID for p in samples),
            tuple(p is not None for p in samples))


def canonicalize(native, t_decision, pose_at):
    """Accept one native set or a sequence of sets, optionally TimedNative.

    Source times and decision times share a clock. Native pose times are
    offsets from acquisition. The output grid is relative to t_decision.
    k counts retained rows, actual_k counts usable full-horizon candidates.
    Duplicate detection is scoped to one producer batch, preserving independent
    predictions from different producers. A missing row may be None or empty.
    """
    decision_time = _number(t_decision)
    if not callable(pose_at):
        raise TypeError('pose_at must be callable')
    cache = {}

    def ego(t):
        if t not in cache:
            cache[t] = _pose(pose_at(t))
        return cache[t]

    batches = native if isinstance(native, (tuple, list)) else (native,)
    result = []
    for item in batches:
        timed = item if isinstance(item, TimedNative) else TimedNative(item)
        batch = timed.native
        flow = hasattr(batch, 'trajectories')
        if flow == hasattr(batch, 'pred_traj'):
            raise ValueError('expected exactly one planner schema')
        producer = 'M07' if flow else 'M08'
        cfg = batch.settings if flow else batch.config
        sample = batch.frame_id if flow else batch.sample_id
        if not all(isinstance(v, str) and v.strip() for v in
                   (sample, cfg.run_id, cfg.split, cfg.source_version)):
            raise ValueError('missing sample or run provenance')
        source_time = timed.source_time
        if source_time is None:
            source_time = batch.t0 if flow else getattr(batch, 't0', decision_time)
        source_time = _number(source_time)
        available = timed.available_at
        if available is None:
            available = getattr(batch, 'available_at', source_time)
        available = _number(available)
        if available < source_time:
            raise ValueError('availability precedes acquisition')
        late = available > decision_time
        age = decision_time - source_time
        convention = _convention(batch, flow)
        tol = _tolerances(cfg, flow)
        rows = tuple(batch.trajectories if flow else batch.pred_traj)
        seeds = timed.seeds if timed.seeds is not None else getattr(batch, 'seeds', None)
        if seeds is not None and len(seeds) != len(rows):
            raise ValueError('seed count differs from candidate count')
        duplicate_indices = set()
        for a, b in getattr(batch, 'duplicate_pairs', ()):
            if type(a) is not int or type(b) is not int or not 0 <= a < b < len(rows):
                raise ValueError('invalid duplicate pair')
            duplicate_indices.add(b)
        seen = set()
        for index, row in enumerate(rows):
            seed = seeds[index] if seeds is not None else None
            if flow and row is not None:
                if seed is not None and row.seed != seed:
                    raise ValueError('candidate seed mismatch')
                seed = row.seed
            if seed is not None and (type(seed) is not int or seed < 0):
                raise ValueError('invalid seed')
            raw = row.poses if flow and row is not None else row
            missing = raw is None or len(raw) == 0
            raw_poses = () if missing else tuple(_pose(p) for p in raw)
            raw_times = () if missing else tuple(_number(t) for t in
                                                   (row.times_s if flow else batch.times_s))
            signature = (raw_times, raw_poses)
            duplicate = index in duplicate_indices or (not missing and signature in seen)
            if not missing:
                seen.add(signature)
            if missing:
                poses, mask, remaining = (INVALID,) * 40, (False,) * 40, 0.0
            else:
                remaining = max(0.0, raw_times[-1] - age) if raw_times else 0.0
                if late:
                    # Validate late input without querying future ego poses.
                    if len(raw_times) != len(raw_poses) or any(
                            a >= b for a, b in zip((0.0,) + raw_times, raw_times)):
                        raise ValueError('invalid late candidate timestamps')
                    poses, mask = (INVALID,) * 40, (False,) * 40
                else:
                    poses, mask = _resample(raw_times, raw_poses, ego(source_time),
                                            ego(decision_time), age, convention, tol)
            result.append(Candidate(producer, sample, index, seed, source_time,
                                    available, cfg.run_id, cfg.split, cfg.source_version,
                                    tol, raw_times, raw_poses, poses, mask, remaining,
                                    missing, duplicate, late, batch))
    return CandidateSet(decision_time, tuple(result))

# Public name used by pipeline consumers.
CandidatePool = CandidateSet
