"""M23: propagate synthetic or application-supplied evidence to decision time.

All timestamps and durations are integer nanoseconds. Positions are metres,
velocities are metres/second. ego_motion(frame_ns, decision_ns) returns
(dx, dy, yaw_radians), mapping the source frame into decision ego axes.
Use identity_motion for evidence already expressed in decision axes.

Track rows contain track_id, identity, measured_ns, position and velocity.
Optional modes contain absolute (time_ns, x, y) samples in the track's
coordinate frame. Samples are positions, never incremental displacements.
Optional support_ns is measured from forecast_start_ns. A fallback without
explicit support has no forward prediction support. Uncertainty is retained
as source evidence. The propagated error envelope is uncalibrated.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field
from math import cos, sin, hypot, isfinite
from types import MappingProxyType
from typing import Optional


NS = 1_000_000_000


def identity_motion(frame_ns, decision_ns):
    return (0.0, 0.0, 0.0)


def _time(value):
    if type(value) is not int or value < 0:
        raise ValueError('expected nonnegative integer nanoseconds')
    return value


def _number(value):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError('expected finite number')
    return float(value)


def _pair(value):
    x, y = value
    return (_number(x), _number(y))


def _id(value):
    if type(value) is int or (type(value) is str and value.strip()):
        return value
    raise ValueError('invalid identifier')


def _freeze(value):
    if isinstance(value, Mapping):
        return MappingProxyType({k: _freeze(v) for k, v in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(v) for v in value)
    if type(value) is float:
        _number(value)
    if value is None or type(value) in (str, bytes, int, float, bool):
        return value
    raise TypeError('unsupported evidence value')


@dataclass(frozen=True)
class Provenance:
    run_id: str
    split: str
    source_version: str
    atol: float = 1e-6
    rtol: float = 1e-6

    def __post_init__(self):
        for value in (self.run_id, self.split, self.source_version):
            if not isinstance(value, str) or not value.strip():
                raise ValueError('missing provenance')
        if min(_number(self.atol), _number(self.rtol)) < 0:
            raise ValueError('negative tolerance')


@dataclass(frozen=True)
class TrackBatch:
    rows: tuple
    provenance: Provenance
    previous_identities: Mapping = field(default_factory=dict)
    frame_id: str = ''
    version: int = 1
    acceleration_bound: float = 0.0
    rejected_motion: tuple = ()

    def __post_init__(self):
        if not isinstance(self.provenance, Provenance):
            raise TypeError('expected Provenance')
        if type(self.version) is not int or self.version < 1:
            raise ValueError('invalid snapshot version')
        if _number(self.acceleration_bound) < 0:
            raise ValueError('negative acceleration bound')
        object.__setattr__(self, 'rows', _freeze(tuple(self.rows)))
        object.__setattr__(self, 'previous_identities', _freeze(self.previous_identities))
        object.__setattr__(self, 'rejected_motion', _freeze(self.rejected_motion))

    @classmethod
    def from_m02(cls, actors, forecasts=None, *, previous=None, version=1,
                 acceleration_bound=0.0):
        """Adapt M02 evidence, matching motion by both ID and stable identity.

        M02 rows use position, velocity and optional modes/support_ns. Its
        exported coordinates are expressed in the ego frame at actors.t0.
        """
        cfg = actors.config
        provenance = Provenance(cfg.run_id, cfg.split, cfg.source_version,
                                cfg.atol, cfg.rtol)
        if previous is not None and (previous.config != cfg or previous.t0 >= actors.t0):
            raise ValueError('incompatible previous evidence')
        motion = {}
        rejected = []
        if forecasts is not None:
            if (forecasts.frame_id != actors.frame_id or forecasts.t0 != actors.t0
                    or forecasts.config != cfg):
                raise ValueError('incompatible forecast evidence')
            rejected.extend(forecasts.rejected_motion)
            if forecasts.motion.available:
                for row in forecasts.motion.data:
                    key = (_id(row['track_id']), _id(row['identity']))
                    if key in motion:
                        raise ValueError('duplicate motion row')
                    motion[key] = row
        rows = []
        for source in (actors.tracks.data if actors.tracks.available else ()):
            row = dict(source)
            tid = _id(row['track_id'])
            key = (tid, _id(row['identity']))
            row.setdefault('measured_ns', actors.tracks.source_time)
            row.setdefault('frame_ns', actors.t0)
            row.setdefault('visible', actors.visibility_mask.get(tid, False))
            prediction = motion.pop(key, None)
            if prediction is not None:
                row['forecast_start_ns'] = prediction.get('forecast_start_ns', forecasts.motion.source_time)
                row['modes'] = prediction.get('modes', ())
                if 'support_ns' in prediction:
                    row['support_ns'] = prediction['support_ns']
            rows.append(row)
        rejected.extend(motion.keys())
        return cls(tuple(rows), provenance,
                   previous.identities if previous is not None else {},
                   actors.frame_id, version, acceleration_bound, tuple(rejected))


@dataclass(frozen=True)
class MotionMode:
    mode_id: object
    samples: tuple
    remaining_ns: int
    valid: bool
    weight: float


@dataclass(frozen=True)
class PropagatedTrack:
    track_id: object
    identity: object
    measured_ns: int
    forecast_start_ns: int
    decision_ns: int
    age_ns: int
    position: tuple
    velocity: tuple
    visible: bool
    uncertainty: object
    error_envelope_m: float
    modes: tuple
    remaining_ns: int
    support_mask: bool
    method: str
    version: int


@dataclass(frozen=True)
class EvidenceSnapshot:
    decision_ns: int
    version: int
    frame_id: str
    provenance: Provenance
    tracks: tuple
    dropped: tuple
    identity_changes: tuple
    exhausted: tuple
    rejected_motion: tuple


@dataclass(frozen=True)
class ErrorPoint:
    age_ns: int
    count: int
    mean_error_m: float
    max_error_m: float


@dataclass(frozen=True)
class ErrorCurve:
    provenance: Provenance
    points: tuple


def _alignment(ego_motion, frame_ns, decision_ns):
    dx, dy, yaw = map(_number, ego_motion(frame_ns, decision_ns))
    c, s = cos(yaw), sin(yaw)

    def rotate(vector):
        x, y = _pair(vector)
        return _pair((c * x - s * y, s * x + c * y))

    def position(point):
        x, y = rotate(point)
        return _pair((x + dx, y + dy))

    return position, rotate


def _at(samples, query):
    """Interpolate within native support without extrapolating."""
    if not samples or query < samples[0][0] or query > samples[-1][0]:
        raise ValueError('query outside native support')
    for i, (t, x, y) in enumerate(samples):
        if t == query:
            return (query, x, y)
        if t > query:
            a, px, py = samples[i - 1]
            fraction = (query - a) / (t - a)
            return (query, *_pair((px + fraction * (x - px), py + fraction * (y - py))))
    raise ValueError('unreachable query')


def _mode(raw, index, start, decision, endpoint, transform):
    samples = []
    for timestamp, x, y in raw['samples']:
        timestamp = _time(timestamp)
        if timestamp < start or (samples and timestamp <= samples[-1][0]):
            raise ValueError('invalid native sample times')
        samples.append((timestamp, *transform((x, y))))
    weight = _number(raw.get('weight', 1.0))
    if weight < 0:
        raise ValueError('negative mode weight')
    mode_id = _id(raw.get('mode_id', index))
    if not samples:
        return MotionMode(mode_id, (), 0, False, weight)
    end = samples[-1][0] if endpoint is None else min(endpoint, samples[-1][0])
    if decision < samples[0][0] or decision > end:
        return MotionMode(mode_id, (), 0, False, weight)
    remaining = end - decision
    clipped = [_at(samples, decision)]
    clipped.extend(point for point in samples if decision < point[0] < end)
    if remaining:
        clipped.append(_at(samples, end))
    return MotionMode(mode_id, tuple(clipped), remaining, remaining > 0, weight)


def propagate(tracks, t_decision, ego_motion):
    """Return one immutable snapshot shared by all downstream consumers.

    TrackBatch supplies provenance and version. Bare rows are supported for
    synthetic fixtures with explicit synthetic provenance. The highest-weight
    available native mode supplies the decision position. Constant velocity
    is used only when no native position covers the decision. A terminal
    native position remains usable at its timestamp with forward mask off.
    """
    decision = _time(t_decision)
    if not isinstance(tracks, TrackBatch):
        tracks = TrackBatch(tuple(tracks), Provenance('synthetic', 'synthetic', 'unspecified'))
    seen = set()
    changes, exhausted, result = [], [], []
    for row in tracks.rows:
        tid, identity = _id(row['track_id']), _id(row['identity'])
        if tid in seen:
            raise ValueError('duplicate track ID')
        seen.add(tid)
        old = tracks.previous_identities.get(tid)
        if old is not None and old != identity:
            changes.append((tid, old, identity))
        measured = _time(row['measured_ns'])
        start = _time(row.get('forecast_start_ns', measured))
        frame = _time(row.get('frame_ns', measured))
        if max(measured, start, frame) > decision:
            raise ValueError('future evidence')
        age = decision - measured
        dt = age / NS
        transform, rotate = _alignment(ego_motion, frame, decision)
        position = transform(row['position'])
        velocity = rotate(row['velocity'])
        endpoint = start + _time(row['support_ns']) if 'support_ns' in row else None
        modes = tuple(_mode(raw, i, start, decision, endpoint, transform)
                      for i, raw in enumerate(row.get('modes', ())))
        if len({mode.mode_id for mode in modes}) != len(modes):
            raise ValueError('duplicate mode ID')
        available = [mode for mode in modes if mode.samples]
        if available:
            selected = max(available, key=lambda mode: (mode.valid, mode.weight))
            position = selected.samples[0][1:]
            method = 'native'
        else:
            position = _pair(tuple(p + v * dt for p, v in zip(position, velocity)))
            method = 'constant_velocity'
        if modes:
            remaining = max(mode.remaining_ns for mode in modes)
        else:
            remaining = max(0, endpoint - decision) if endpoint is not None else 0
        if not remaining and (modes or endpoint is not None):
            exhausted.append(tid)
        visible = row.get('visible', False)
        if type(visible) is not bool:
            raise ValueError('invalid visibility')
        initial_error = _number(row.get('error_envelope_m', 0.0))
        if initial_error < 0:
            raise ValueError('negative error envelope')
        envelope = _number(initial_error + 0.5 * tracks.acceleration_bound * dt * dt)
        result.append(PropagatedTrack(tid, identity, measured, start, decision,
                      age, position, velocity, visible, _freeze(row.get('uncertainty')),
                      envelope, modes, remaining, remaining > 0, method, tracks.version))
    dropped = tuple(tid for tid in tracks.previous_identities if tid not in seen)
    return EvidenceSnapshot(decision, tracks.version, tracks.frame_id,
                            tracks.provenance, tuple(result), dropped,
                            tuple(changes), tuple(exhausted), tracks.rejected_motion)


def error_curve(snapshots, truth):
    """Aggregate Euclidean errors by exact measurement age in memory.

    Inject truth(snapshot, track) returning decision-frame (x, y) or None.
    """
    groups = {}
    provenance = None
    for snapshot in snapshots:
        if provenance is None:
            provenance = snapshot.provenance
        elif provenance != snapshot.provenance:
            raise ValueError('mixed provenance')
        for track in snapshot.tracks:
            reference = truth(snapshot, track)
            if reference is None:
                continue
            x, y = _pair(reference)
            error = _number(hypot(track.position[0] - x, track.position[1] - y))
            groups.setdefault(track.age_ns, []).append(error)
    if provenance is None:
        raise ValueError('at least one snapshot required')
    return ErrorCurve(provenance, tuple(
        ErrorPoint(age, len(errors), sum(errors) / len(errors), max(errors))
        for age, errors in sorted(groups.items())))
