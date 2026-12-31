"""M00: Validate normalized, versioned observation snapshots from injected readers."""
from collections.abc import Mapping
from dataclasses import dataclass
from math import isfinite


_PROVENANCE = ('log', 'episode', 'split', 'source_sha', 'transform_sha')
_FIELDS = frozenset(_PROVENANCE) | {'frames', 'ego_history', 'route'}
_CAMERA_FIELDS = frozenset({'camera', 'ref', 'capture_ns', 'seq'})


@dataclass(frozen=True)
class ObservationBatch:
    frame_id: str
    cutoff_ns: int
    provenance: tuple
    frames: tuple
    ego_history: tuple
    route: tuple


def _check(condition, reason):
    if not condition:
        raise ValueError(reason)


def _point(value):
    _check(
        isinstance(value, (tuple, list)) and len(value) == 2
        and all(type(v) in (int, float) and isfinite(v) for v in value),
        'invalid xy',
    )
    return tuple(value)


def _timestamp(value, cutoff_ns):
    _check(type(value) is int and 0 <= value <= cutoff_ns,
           'future or invalid timestamp')
    return value


def _read_frames(records, allowed_refs, cutoff_ns):
    frames = []
    seen = {}
    for record in records:
        _check(isinstance(record, Mapping) and set(record) == _CAMERA_FIELDS,
               'invalid camera fields')
        camera = record['camera']
        ref = record['ref']
        capture_ns = _timestamp(record['capture_ns'], cutoff_ns)
        seq = record['seq']
        _check(isinstance(camera, str) and camera
               and isinstance(ref, str) and ref, 'invalid reference')
        _check(seq is None or (type(seq) is int and seq >= 0),
               'invalid sequence')
        _check(ref in allowed_refs and allowed_refs[ref] == (camera, capture_ns, seq),
               'reference mismatch')
        prior = seen.setdefault((camera, capture_ns), set())
        _check(not prior or (None not in prior and seq is not None and seq not in prior),
               'ambiguous frame')
        prior.add(seq)
        frames.append((camera, capture_ns, seq, ref))
    return tuple(sorted(frames))


def read_batch(source, frame_id, cutoff_ns):
    """Read one snapshot and append exactly one decision to source.audit.

    The injected source supplies records, allowed_refs and an appendable audit.
    Source-specific normalization occurs upstream of this validation boundary.
    """
    entry = {'frame': frame_id, 'cutoff_ns': cutoff_ns, 'accepted': False}
    source.audit.append(entry)
    try:
        _check(type(cutoff_ns) is int and cutoff_ns >= 0, 'invalid cutoff')
        _check(isinstance(frame_id, str) and frame_id, 'invalid frame id')
        row = source.records[frame_id]
        _check(isinstance(row, Mapping), 'invalid observation record')
        provenance = tuple(row.get(key) for key in _PROVENANCE)
        if all(isinstance(value, str) and value for value in provenance):
            entry['provenance'] = provenance
        _check(set(row) == _FIELDS, 'missing or forbidden field')
        _check('provenance' in entry, 'missing provenance')
        frames = _read_frames(row['frames'], source.allowed_refs, cutoff_ns)
        ego = tuple((_timestamp(t, cutoff_ns), _point(xy))
                    for t, xy in row['ego_history'])
        route = tuple(_point(xy) for xy in row['route'])
        _check(frames and ego and route, 'empty observation')
        batch = ObservationBatch(frame_id, cutoff_ns, provenance, frames, ego, route)
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        entry['reason'] = str(exc) or type(exc).__name__
        raise ValueError(entry['reason']) from exc
    entry['accepted'] = True
    return batch
