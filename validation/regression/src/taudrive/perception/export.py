"""M02: Independent visual evidence export.

Injected adapters operate on synthetic or application-supplied scene data.
Times are integer nanoseconds. Coordinates are decision-time ego coordinates.
The model adapter supplies infer(scene, history) and finish(intermediate).
Each available head is a mapping with source_time and data. Track, box and
motion rows carry explicit track_id and identity values. Identity denotes a
stable instance token independent of the tracker-assigned ID.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field
from math import isclose, isfinite
from types import MappingProxyType
from typing import Callable, Optional


HEADS = ('tracks', 'boxes', 'lanes', 'occupancy', 'motion', 'signals')


def _freeze(value):
    """Detach tensor-like inputs before copying only selected evidence."""
    if callable(getattr(value, 'detach', None)):
        value = value.detach()
        if callable(getattr(value, 'cpu', None)):
            value = value.cpu()
        if callable(getattr(value, 'tolist', None)):
            value = value.tolist()
        else:
            raise TypeError('detached tensor must support tolist')
    if isinstance(value, Mapping):
        return MappingProxyType({k: _freeze(v) for k, v in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(v) for v in value)
    if type(value) is float and not isfinite(value):
        raise ValueError('non-finite evidence')
    if value is None or type(value) in (str, int, float, bool, bytes):
        return value
    raise TypeError('unsupported evidence value')


def _identifier(value):
    if type(value) is int or (isinstance(value, str) and value.strip()):
        return value
    raise ValueError('invalid identity')


@dataclass(frozen=True)
class EvidenceConfig:
    run_id: str
    split: str
    source_version: str
    atol: float = 1e-6
    rtol: float = 1e-6
    purpose: str = 'M23'
    dataset: str = 'synthetic'
    model_config: str = ''
    weights_version: str = ''

    def __post_init__(self):
        for value in (self.run_id, self.split, self.source_version, self.purpose):
            if not isinstance(value, str) or not value.strip():
                raise ValueError('missing provenance')
        for value in (self.atol, self.rtol):
            if type(value) not in (int, float) or not isfinite(value) or value < 0:
                raise ValueError('invalid tolerance')
        if self.dataset not in ('synthetic', 'CARLA', 'NAVSIM'):
            raise ValueError('unsupported dataset')


@dataclass(frozen=True)
class ExportHistory:
    model: object
    config: EvidenceConfig
    model_history: tuple = ()
    previous: Optional['ActorEvidence'] = None
    ego_lane: object = None
    detect_regions: Optional[Callable] = None
    classify_color: Optional[Callable] = None
    associate_signal: Optional[Callable] = None
    validate_model: Optional[Callable] = None
    validate_geometry: Optional[Callable] = None


@dataclass(frozen=True)
class EvidenceField:
    source_time: Optional[int]
    data: object
    reason: Optional[str] = None

    @property
    def available(self):
        return self.reason is None


@dataclass(frozen=True)
class SignalEvidence:
    region: object
    color: str
    lane_id: object
    stop_line_id: object
    relevant: bool

    @property
    def ego_color(self):
        return self.color if self.relevant else 'unknown'


@dataclass(frozen=True)
class ActorEvidence:
    frame_id: str
    t0: int
    config: EvidenceConfig
    tracks: EvidenceField
    boxes: EvidenceField
    lanes: EvidenceField
    signals: EvidenceField
    visibility_mask: Mapping
    identities: Mapping
    identity_changes: tuple
    coverage: Mapping
    c10_plan: Optional[EvidenceField] = None


@dataclass(frozen=True)
class ForecastEvidence:
    frame_id: str
    t0: int
    config: EvidenceConfig
    motion: EvidenceField
    occupancy: EvidenceField
    rejected_motion: tuple
    coverage: Mapping


@dataclass(frozen=True)
class EquivalenceReport:
    config: EvidenceConfig
    equivalent: bool
    differences: tuple


def _missing(reason, timestamp=None):
    return EvidenceField(timestamp, None, reason)


def _head(raw, name, t0):
    head = raw.get(name)
    if head is None:
        return _missing('head_missing')
    if not isinstance(head, Mapping):
        raise ValueError('invalid head ' + name)
    timestamp = head.get('source_time')
    if type(timestamp) is not int or not 0 <= timestamp <= t0:
        raise ValueError('invalid source time for ' + name)
    if head.get('data') is None:
        return _missing('output_missing', timestamp)
    return EvidenceField(timestamp, head['data'])


def _rows(head):
    if not head.available:
        return ()
    if not isinstance(head.data, (tuple, list)):
        raise ValueError('expected evidence rows')
    if any(not isinstance(row, Mapping) for row in head.data):
        raise ValueError('invalid evidence row')
    return head.data


def _snapshot(head):
    if not head.available:
        return head
    return EvidenceField(head.source_time, _freeze(head.data))


def _validate(scene, history):
    if type(scene.t0) is not int or scene.t0 < 0:
        raise ValueError('invalid decision time')
    cfg = history.config
    previous = history.previous
    if previous is not None:
        if previous.t0 >= scene.t0 or previous.config != cfg:
            raise ValueError('incompatible or non-causal history')
    if cfg.dataset == 'CARLA':
        if (not cfg.model_config or not cfg.weights_version or
                history.validate_model is None or
                history.validate_model(cfg.model_config, cfg.weights_version) is not True):
            raise ValueError('CARLA Tiny configuration and weights require verification')
    if cfg.dataset == 'NAVSIM':
        if (history.validate_geometry is None or
                history.validate_geometry(scene.calibration) is not True):
            raise ValueError('NAVSIM camera geometry requires verification')


def _signals(scene, history, lanes):
    if any(fn is None for fn in (history.detect_regions, history.classify_color,
                                  history.associate_signal)):
        return _missing('signal_adapter_missing')
    # The detector supplies timestamped regions including their image crops.
    detected = history.detect_regions(scene)
    head = _head({'signals': detected}, 'signals', scene.t0)
    if not head.available:
        return head
    results = []
    for row in _rows(head):
        if row.get('region') is None or row.get('crop') is None:
            raise ValueError('signal region and crop required')
        region = _freeze(row['region'])
        color = history.classify_color(_freeze(row['crop']))
        if color not in ('red', 'yellow', 'green', 'unknown'):
            color = 'unknown'
        association = history.associate_signal(region, lanes.data) if lanes.available else None
        lane = stop = None
        if association is not None:
            lane, stop = association
            if lane is not None:
                lane = _identifier(lane)
            if stop is not None:
                stop = _identifier(stop)
        relevant = (lane is not None and stop is not None and
                    type(lane) is type(history.ego_lane) and lane == history.ego_lane)
        results.append(SignalEvidence(region, color, lane, stop, relevant))
    return EvidenceField(head.source_time, tuple(results))


def _extract(scene, history, raw):
    if not isinstance(raw, Mapping):
        raise ValueError('model intermediate must be a mapping')
    t0 = scene.t0
    tracks = _head(raw, 'tracks', t0)
    boxes = _head(raw, 'boxes', t0)
    motion = _head(raw, 'motion', t0)
    lanes = _snapshot(_head(raw, 'lanes', t0))
    occupancy = _snapshot(_head(raw, 'occupancy', t0))
    identities, visible, track_rows = {}, {}, []
    previous = history.previous
    old = previous.identities if previous is not None else {}
    old_by_identity = {token: key for key, token in old.items()}
    changes = []
    for row in _rows(tracks):
        key = _identifier(row.get('track_id'))
        token = _identifier(row.get('identity'))
        if key in identities or token in identities.values():
            raise ValueError('ambiguous track identity')
        seen = row.get('visible')
        if type(seen) is not bool:
            raise ValueError('explicit visibility required')
        identities[key] = token
        visible[key] = seen
        if key in old and old[key] != token:
            changes.append(('id_reused', key, old[key], token))
        if token in old_by_identity and old_by_identity[token] != key:
            changes.append(('id_changed', token, old_by_identity[token], key))
        track_rows.append(_freeze({k: row[k] for k in
                                   ('track_id', 'identity', 'visible', 'class', 'score', 'state')
                                   if k in row}))
    if tracks.available:
        tracks = EvidenceField(tracks.source_time, tuple(track_rows))
    # Absence from a current track head cannot establish visibility or free space.
    for key in old:
        visible.setdefault(key, False)

    def linked(head, value_name):
        if not head.available:
            return head, ()
        rows, rejected, used = [], [], set()
        for index, row in enumerate(_rows(head)):
            key, token = row.get('track_id'), row.get('identity')
            try:
                _identifier(key)
                _identifier(token)
            except ValueError:
                rejected.append((index, 'missing_identity'))
                continue
            if key not in identities or identities[key] != token:
                rejected.append((index, 'unproven_identity'))
                continue
            if key in used:
                raise ValueError('duplicate linked evidence')
            if row.get(value_name) is None:
                rejected.append((index, 'value_missing'))
                continue
            used.add(key)
            rows.append(_freeze({'track_id': key, 'identity': token,
                                 value_name: row[value_name]}))
        if rejected and not rows:
            return _missing('no_proven_links', head.source_time), tuple(rejected)
        return EvidenceField(head.source_time, tuple(rows)), tuple(rejected)

    boxes, bad_boxes = linked(boxes, 'box')
    motion, bad_motion = linked(motion, 'modes')
    signals = _signals(scene, history, lanes)
    plan = None
    if history.config.purpose == 'C10':
        plan = _snapshot(_head(raw, 'plan', t0))
    fields = dict(zip(HEADS, (tracks, boxes, lanes, occupancy, motion, signals)))
    coverage = {}
    for name, head in fields.items():
        rejected = bad_boxes if name == 'boxes' else bad_motion if name == 'motion' else ()
        coverage[name] = {'available': head.available, 'source_time': head.source_time,
                          'reason': head.reason, 'rejected': rejected,
                          'partial': head.available and bool(rejected)}
    coverage = _freeze(coverage)
    actor = ActorEvidence(scene.frame_id, t0, history.config, tracks, boxes, lanes,
                          signals, _freeze(visible), _freeze(identities), tuple(changes),
                          coverage, plan)
    forecast = ForecastEvidence(scene.frame_id, t0, history.config, motion, occupancy,
                                bad_motion, coverage)
    return actor, forecast


def forward_test(scene, history, *, return_evidence=False):
    """Capture evidence before the injected model cleans its intermediate data.

    Disabled calls return the original model result. Enabled calls return
    (original_result, (actor_evidence, forecast_evidence)).
    """
    _validate(scene, history)
    raw = history.model.infer(scene, history.model_history)
    evidence = _extract(scene, history, raw) if return_evidence else None
    primary = history.model.finish(raw)
    return (primary, evidence) if return_evidence else primary


def export_evidence(scene, history):
    """Return ActorEvidence and ForecastEvidence using injected model adapters."""
    return forward_test(scene, history, return_evidence=True)[1]


def compare_outputs(disabled, enabled, config):
    """Compare primary outputs from independently reset, equivalent model runs."""
    differences = []

    def visit(a, b, path):
        if isinstance(a, Mapping) and isinstance(b, Mapping):
            if set(a) != set(b):
                differences.append(path + '.keys')
            for key in a:
                if key in b:
                    visit(a[key], b[key], path + '[' + repr(key) + ']')
        elif isinstance(a, tuple) and isinstance(b, tuple):
            if len(a) != len(b):
                differences.append(path + '.length')
            for i, (left, right) in enumerate(zip(a, b)):
                visit(left, right, path + '[' + str(i) + ']')
        elif type(a) is float and type(b) is float:
            if not isclose(a, b, abs_tol=config.atol, rel_tol=config.rtol):
                differences.append(path)
        elif type(a) is not type(b) or a != b:
            differences.append(path)

    visit(_freeze(disabled), _freeze(enabled), 'output')
    return EquivalenceReport(config, not differences, tuple(differences))
