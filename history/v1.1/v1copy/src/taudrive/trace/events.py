"""M17: Immutable decision traces and deterministic, in-memory replay."""
from collections.abc import Mapping
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import zip_longest
import json
from math import isfinite


class DuplicateIdentity(ValueError):
    pass


class MissingParent(ValueError):
    pass


class DigestMismatch(ValueError):
    pass


_ID_FIELDS = {
    'observation': 'obs_id', 'candidate': 'candidate_id',
    'reference': 'ref_id', 'solve': 'solve_id',
    'authorization': 'auth_id', 'write': 'write_id',
}
_CONTEXT = ('run_id', 'episode_id', 'split', 'source_version')
_REPLAY = ('gru', 'rng', 'candidate_order', 'mask')


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('invalid ' + name)
    return value


def _canonical(value):
    def check(item):
        if isinstance(item, dict):
            for key, child in item.items():
                _text(key, 'metadata key')
                check(child)
        elif isinstance(item, (tuple, list)):
            for child in item:
                check(child)
        elif type(item) is float:
            if not isfinite(item):
                raise ValueError('non-finite metadata')
        elif item is not None and type(item) not in (str, int, bool):
            raise ValueError('unsupported metadata')
    check(value)
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False)


def _digest(value):
    return sha256(_canonical(value).encode('utf-8')).hexdigest()


def _validate_metadata(data):
    for name in (*_CONTEXT, *_ID_FIELDS.values(), 'decision_id', 'evidence_id'):
        if name in data:
            _text(data[name], name)
    if data.get('reason') is not None:
        _text(data['reason'], 'reason')
    if 'accepted' in data and type(data['accepted']) is not bool:
        raise ValueError('invalid acceptance state')
    if (data.get('accepted') is False or data['kind'] in ('rejected', 'rejection')) and not data.get('reason'):
        raise ValueError('missing rejection reason')
    if 'replay' in data or data['kind'] == 'checkpoint':
        state = data.get('replay')
        if not isinstance(state, dict) or any(state.get(k) is None for k in _REPLAY):
            raise ValueError('incomplete replay state')
        order = state['candidate_order']
        if not isinstance(order, (list, tuple)):
            raise ValueError('invalid candidate order')
        if len({_text(k, 'candidate') for k in order}) != len(order):
            raise DuplicateIdentity('duplicate replay candidate')
        mask = state['mask']
        if isinstance(mask, (list, tuple)):
            if len(mask) != len(order) or any(type(v) is not bool for v in mask):
                raise ValueError('invalid replay mask')
        else:
            _text(mask, 'mask reference')
    tensors = data.get('tensors', [])
    if not isinstance(tensors, (list, tuple)):
        raise ValueError('invalid tensor references')
    for tensor in tensors:
        if not isinstance(tensor, dict) or set(tensor) != {'ref', 'shape', 'dtype', 'hash'}:
            raise ValueError('invalid tensor reference')
        for name in ('ref', 'dtype', 'hash'):
            _text(tensor[name], name)
        if not isinstance(tensor['shape'], (list, tuple)) or any(type(n) is not int or n < 0 for n in tensor['shape']):
            raise ValueError('invalid tensor shape')


@dataclass(frozen=True)
class DecisionTrace:
    key: str
    kind: str
    timestamp: int
    parents: tuple
    payload_hash: str
    digest: str
    config_hash: str = ''
    reason: str | None = None
    metadata_json: str = '{}'
    parent_digests: tuple = ()
    _links: tuple = field(default=(), repr=False, compare=False)

    @property
    def metadata(self):
        return json.loads(self.metadata_json)

    @property
    def payload(self):
        return self.metadata

    def record(self):
        return {'event': self.metadata, 'parents': list(self.parents),
                'parent_digests': list(self.parent_digests),
                'payload_hash': self.payload_hash, 'digest': self.digest}


def _ancestors(parents):
    seen = {}
    pending = list(parents)
    while pending:
        node = pending.pop()
        if not isinstance(node, DecisionTrace):
            raise MissingParent('missing parent')
        if node.key in seen:
            if seen[node.key].digest != node.digest:
                raise DuplicateIdentity(node.key)
            continue
        seen[node.key] = node
        if tuple(p.key for p in node._links) != node.parents:
            raise MissingParent(node.key)
        if tuple(p.digest for p in node._links) != node.parent_digests:
            raise DigestMismatch(node.key)
        data = node.metadata
        if (data.get('id'), data.get('kind'), data.get('time_ns'), data.get('config_hash'), data.get('reason')) != (node.key, node.kind, node.timestamp, node.config_hash, node.reason):
            raise DigestMismatch(node.key)
        if _digest([data, node.payload_hash, list(zip(node.parents, node.parent_digests))]) != node.digest:
            raise DigestMismatch(node.key)
        if not node.parents and node.kind != 'camera':
            raise MissingParent(node.key)
        pending.extend(node._links)
    return seen


def append_event(event, parents, payload_hash, *, _skip_ancestor_walk: bool = False):
    """Build a trace from ordered parent traces. Use DecisionLog for run-wide uniqueness."""
    if not isinstance(event, Mapping):
        raise ValueError('invalid event')
    data = dict(event)
    key = _text(data.get('id'), 'id')
    kind = _text(data.get('kind'), 'kind')
    timestamp = data.get('time_ns')
    if type(timestamp) is not int or timestamp < 0:
        raise ValueError('invalid source time')
    config = _text(data.get('config_hash'), 'config_hash')
    _text(payload_hash, 'payload_hash')
    if 'payload_hash' in data and data['payload_hash'] != payload_hash:
        raise DigestMismatch(key)
    if parents is None:
        raise MissingParent(key)
    links = tuple(parents)
    if any(not isinstance(p, DecisionTrace) for p in links):
        raise MissingParent(key)
    keys = tuple(p.key for p in links)
    if len(set(keys)) != len(keys):
        raise DuplicateIdentity('duplicate parent')
    if any(p.timestamp > timestamp for p in links):
        raise ValueError('future parent')
    if kind != 'camera' and not links:
        raise MissingParent(key)
    if kind == 'camera' and links:
        raise ValueError('camera must be a root')
    if not _skip_ancestor_walk:
        history = _ancestors(links)
        if key in history:
            raise DuplicateIdentity(key)
    for name in _CONTEXT:
        values = {p.metadata[name] for p in links if name in p.metadata}
        if name in data:
            values.add(_text(data[name], name))
        if len(values) > 1:
            raise ValueError('inconsistent ' + name)
        if values:
            data[name] = values.pop()
    identity = _ID_FIELDS.get(kind)
    if identity:
        data.setdefault(identity, key)
    if kind == 'write':
        if len(links) != 1 or links[0].kind != 'authorization':
            raise ValueError('one authorization required')
        auth = links[0].metadata
        if auth.get('accepted') is False or auth.get('authorized') is False:
            raise ValueError('rejected authorization')
        for name in ('auth_id', 'candidate_id', 'ref_id', 'solve_id', 'obs_id'):
            if name in auth:
                if data.setdefault(name, auth[name]) != auth[name]:
                    raise ValueError('authorization mismatch: ' + name)
            elif name in data:
                raise ValueError('unverified ' + name)
    if kind == 'authorization' and 'authorized' in data and type(data['authorized']) is not bool:
        raise ValueError('invalid authorization state')
    if kind == 'authorization' and data.get('authorized') is False and not data.get('reason'):
        raise ValueError('missing rejection reason')
    _validate_metadata(data)
    encoded = _canonical(data)
    hashes = tuple(p.digest for p in links)
    digest = _digest([data, payload_hash, list(zip(keys, hashes))])
    return DecisionTrace(key, kind, timestamp, keys, payload_hash, digest,
                         config, data.get('reason'), encoded, hashes, links)


def first_difference(left, right):
    """Return the zero-based first divergent event, including a missing suffix."""
    missing = object()
    for index, (a, b) in enumerate(zip_longest(left, right, fillvalue=missing)):
        if a is missing or b is missing or a.digest != b.digest:
            return index
    return None


class DecisionLog:
    """One append-only run. Inject a payload digest reader or an export sink as needed."""
    def __init__(self, run_id, episode_id, split, source_version, tolerances, *, digest_reader=None):
        context = dict(zip(_CONTEXT, (run_id, episode_id, split, source_version)))
        for name, value in context.items():
            _text(value, name)
        if not isinstance(tolerances, Mapping):
            raise ValueError('invalid tolerances')
        context['tolerances'] = dict(tolerances)
        self._context = _canonical(context)
        self._reader = digest_reader
        self._events = {}
        self._identities = set()
        self._camera_roots = {}
        self._errors = []

    @property
    def events(self):
        return tuple(self._events.values())

    def append_event(self, event, parents, payload_hash):
        data = dict(event)
        key = _text(data.get('id'), 'id')
        try:
            if key in self._events:
                raise DuplicateIdentity(key)
            for name, value in json.loads(self._context).items():
                if data.setdefault(name, value) != value:
                    raise ValueError('inconsistent ' + name)
            if parents is None:
                raise MissingParent(key)
            links = []
            for parent in parents:
                parent_key = parent.key if isinstance(parent, DecisionTrace) else parent
                if not isinstance(parent_key, str) or parent_key not in self._events:
                    raise MissingParent(str(parent_key))
                stored = self._events[parent_key]
                if isinstance(parent, DecisionTrace) and parent != stored:
                    raise DigestMismatch(parent_key)
                links.append(stored)
            trace = append_event(data, links, payload_hash, _skip_ancestor_walk=True)
            name = _ID_FIELDS.get(trace.kind)
            identity = (name, trace.metadata[name]) if name else None
            if identity is not None and identity in self._identities:
                raise DuplicateIdentity(str(identity))
            if self._reader is not None and self._reader(key) != payload_hash:
                raise DigestMismatch(key)
            self._events[key] = trace
            if trace.kind == 'camera':
                self._camera_roots[key] = frozenset((key,))
            else:
                roots = set()
                for p in links:
                    roots.update(self._camera_roots.get(p.key, ()))
                self._camera_roots[key] = frozenset(roots)
            if identity is not None:
                self._identities.add(identity)
            return trace
        except ValueError as exc:
            self._errors.append((key, type(exc).__name__, str(exc)))
            raise

    def cameras(self, key):
        if key not in self._events:
            raise MissingParent(key)
        roots = tuple(sorted(self._camera_roots.get(key, ())))
        if not roots:
            raise MissingParent(key)
        return roots

    def integrity_report(self):
        errors = list(self._errors)
        cameras = {}
        selected = set()
        written = set()
        for key, node in self._events.items():
            data = node.metadata
            parents = tuple(self._events.get(k) for k in node.parents)
            if (key != node.key or any(p is None for p in parents)
                    or tuple(p.digest for p in parents) != node.parent_digests
                    or _digest([data, node.payload_hash, list(zip(node.parents, node.parent_digests))]) != node.digest):
                errors.append((key, 'DigestMismatch', node.key))
            if data.get('selected') is True and 'candidate_id' in data:
                selected.add(data['candidate_id'])
            if node.kind == 'write':
                if 'candidate_id' in data and data.get('accepted') is not False:
                    written.add(data['candidate_id'])
                try:
                    cameras[node.key] = self.cameras(node.key)
                except ValueError as exc:
                    errors.append((node.key, type(exc).__name__, str(exc)))
            if self._reader is not None and self._reader(node.key) != node.payload_hash:
                errors.append((node.key, 'DigestMismatch', node.key))
        return {'context': json.loads(self._context), 'ok': not errors,
                'errors': errors, 'write_cameras': cameras,
                'selected_not_written': sorted(selected - written),
                'event_count': len(self._events)}

    def export(self, sink):
        """Pass detached records, replay data and report to an injected storage adapter."""
        rows = [node.record() for node in self.events]
        replay = {'context': json.loads(self._context),
                  'checkpoints': [row for row in rows if 'replay' in row['event']],
                  'digests': [node.digest for node in self.events]}
        return sink(rows, replay, self.integrity_report())
