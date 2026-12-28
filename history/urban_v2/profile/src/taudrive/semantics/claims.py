"""Normalize a teacher ClaimDraft into source-linked propositions.

Taxonomy and regions are injected. Taxonomy.relations maps source relation
phrases to Relation records. Regions maps source actor phrases to Resolution
records containing candidate track IDs and an optional region ID.
"""

from dataclasses import dataclass, field
from hashlib import sha256
import json
import re
from typing import Mapping, Optional


_FIELDS = ('actor', 'relation', 'time', 'uncertainty')
_TIME = re.compile(r'([+-]?)([0-9]+)(?:\.([0-9]{1,9}))?\s*s')
_SPACE = re.compile(r'\s*')


@dataclass(frozen=True)
class Relation:
    label: str
    kind: str = 'observation'
    polarity: str = 'affirmed'
    rule: Optional[str] = None


@dataclass(frozen=True)
class Resolution:
    candidates: tuple[str, ...] = ()
    region_id: Optional[str] = None


@dataclass(frozen=True)
class Taxonomy:
    relations: Mapping[str, Relation]
    run_id: str
    split: str
    source_version: str
    tolerances: Mapping[str, float] = field(default_factory=dict)
    future_context: bool = False


@dataclass(frozen=True)
class Proposition:
    id: str
    field: str
    value: object
    span: tuple[int, int]


@dataclass(frozen=True)
class ClaimSet:
    frame_id: str
    t0: int
    generation: int
    request_id: str
    status: str
    source: Optional[str]
    propositions: tuple[Proposition, ...]
    resolution: Optional[Resolution]
    run_id: str
    split: str
    source_version: str
    tolerances: tuple[tuple[str, float], ...]
    record_channel: str

    @property
    def actor_id(self):
        if self.resolution and len(self.resolution.candidates) == 1:
            return self.resolution.candidates[0]
        return None


def _normalize(text):
    return ' '.join(text.casefold().split())


def _time_ns(text):
    match = _TIME.fullmatch(text.strip())
    if not match:
        raise ValueError('invalid time offset; expected seconds, e.g. +2 s')
    sign, seconds, fraction = match.groups()
    magnitude = int(seconds) * 10**9 + int((fraction or '').ljust(9, '0'))
    return -magnitude if sign == '-' else magnitude


def _source_fields(source, values):
    """Locate top-level JSON value tokens using Python string offsets."""
    if source is None:
        source = json.dumps(values, ensure_ascii=False)
    document = json.loads(source)
    if not isinstance(document, dict):
        raise ValueError('expected a JSON object as the claim source')
    decoder = json.JSONDecoder()
    cursor = _SPACE.match(source).end() + 1
    spans = {}
    for _ in document:
        key, end = decoder.raw_decode(source, _SPACE.match(source, cursor).end())
        colon = _SPACE.match(source, end).end()
        start = _SPACE.match(source, colon + 1).end()
        value, end = decoder.raw_decode(source, start)
        if key in values:
            if key in spans or value != values[key]:
                raise ValueError(f'inconsistent source field {key!r}')
            spans[key] = (start, end)
        cursor = _SPACE.match(source, end).end() + 1
    if _SPACE.match(source, cursor).end() != len(source) or set(spans) != set(values):
        raise ValueError('duplicate or missing source fields')
    return source, spans


def _proposition(draft, name, value, identity, span):
    payload = (draft.frame_id, draft.t0, draft.generation, name, identity)
    encoded = json.dumps(payload, ensure_ascii=True, separators=(',', ':'))
    return Proposition(sha256(encoded.encode('ascii')).hexdigest(), name, value, span)


def parse_claims(draft, taxonomy, regions):
    """Parse one M03 draft. Unresolved references retain all candidates.

    Offsets are integer nanoseconds relative to draft.t0. Source spans are
    half-open offsets into ClaimSet.source and include the JSON value quotes.
    Future-context records carry the offline label for downstream routing.
    """
    source = draft.raw
    propositions = ()
    resolution = None
    if draft.available:
        values = {name: getattr(draft, name) for name in _FIELDS}
        if any(not isinstance(values[name], str) or not values[name].strip()
               for name in _FIELDS[1:]):
            raise ValueError('relation, time and uncertainty require text')
        if values['actor'] is not None and not isinstance(values['actor'], str):
            raise ValueError('actor must be text or null')
        horizon = _time_ns(values['time'])
        relation_text = _normalize(values['relation'])
        relation = taxonomy.relations.get(relation_text, Relation(relation_text))
        if relation.kind not in ('observation', 'prediction', 'proposed_behavior'):
            raise ValueError('invalid relation kind')
        if relation.polarity not in ('affirmed', 'negated', 'not_visible'):
            raise ValueError('invalid relation polarity')
        if 'görünmüyor' in re.findall(r'\w+', relation_text):
            if relation.polarity == 'negated' or relation.label == 'yok':
                raise ValueError('visibility cannot be mapped to absence')
            relation = Relation(relation.label, relation.kind, 'not_visible', relation.rule)
        actor = _normalize(values['actor'] or '')
        reference = regions.get(actor, Resolution())
        resolution = Resolution(tuple(sorted(set(reference.candidates))), reference.region_id)
        source, spans = _source_fields(source, values)
        uncertainty = _normalize(values['uncertainty'])
        normalized = (
            ('actor', actor or None, (actor, resolution.candidates, resolution.region_id)),
            ('relation', relation, (relation.label, relation.kind, relation.polarity,
                                    relation.rule, horizon)),
            ('time', horizon, horizon),
            ('uncertainty', uncertainty, (uncertainty, horizon)),
        )
        propositions = tuple(_proposition(draft, name, value, identity, spans[name])
                             for name, value, identity in normalized)
    return ClaimSet(draft.frame_id, draft.t0, draft.generation, draft.request_id,
                    draft.status, source, propositions, resolution, taxonomy.run_id,
                    taxonomy.split, taxonomy.source_version,
                    tuple(sorted(taxonomy.tolerances.items())),
                    'offline' if taxonomy.future_context else 'online')
