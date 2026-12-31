"""M06 grounding over injected, source-linked evidence.

The snapshot adapter projects M23 tracks or modes into Evidence rows using
application-provided region geometry, identity associations, and visibility.
A forecast row describes one explicitly supported target time. Coverage of a
forecast horizon must be established by the adapter before emitting that row.
All timestamps and durations are integer nanoseconds.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from enum import Enum
from math import isfinite
from typing import Callable, Mapping, Optional

NS = 1_000_000_000


class Status(str, Enum):
    SUPPORTED = 'SUPPORTED'
    CONTRADICTED = 'CONTRADICTED'
    UNKNOWN = 'UNKNOWN'
    CONFLICT = 'CONFLICT'
    STALE = 'STALE'


@dataclass(frozen=True)
class Metadata:
    run_id: str
    split: str
    source_version: str
    tolerances: tuple = ()


@dataclass(frozen=True)
class Evidence:
    predicate: str
    region_id: object
    actor_id: object
    target_ns: int
    measured_ns: int
    family: str
    source_ref: str
    truth: Optional[bool]
    visible: Optional[bool]
    prediction: bool = False
    # Lower bound on elapsed age if the measurement predates episode zero.
    age_floor_ns: int = 0

    def __post_init__(self):
        if type(self.age_floor_ns) is not int or self.age_floor_ns < 0:
            raise ValueError("invalid age floor")
        if any(type(t) is not int or t < 0 for t in
               (self.target_ns, self.measured_ns)):
            raise ValueError('invalid evidence timestamp')
        if not self.family or not self.source_ref:
            raise ValueError('source family and reference are required')
        if any(v is not None and type(v) is not bool for v in
               (self.truth, self.visible)):
            raise ValueError('invalid evidence truth or visibility')


@dataclass(frozen=True)
class Snapshot:
    t_decision: int
    rows: tuple[Evidence, ...]
    metadata: Metadata
    frame_id: Optional[str] = None


@dataclass(frozen=True)
class Rule:
    predicate: str
    max_age_ns: int
    absence_when: Optional[bool] = None
    actor_required: bool = False

    def __post_init__(self):
        if type(self.max_age_ns) is not int or self.max_age_ns < 0:
            raise ValueError('invalid evidence age limit')
        if self.absence_when is not None and type(self.absence_when) is not bool:
            raise ValueError('invalid absence polarity')


@dataclass(frozen=True)
class Rules:
    by_label: Mapping[str, Rule]
    compact_regions: Mapping[str, object] = field(default_factory=dict)
    calibrate: Optional[Callable[[float], float]] = None


@dataclass(frozen=True)
class GroundedClaim:
    claim_ref: object
    proposition_refs: tuple
    label: Optional[str]
    region_id: object
    actor_id: object
    target_ns: Optional[int]
    status: Status
    support_score: Optional[float]
    confidence: Optional[float]
    evidence: tuple[Evidence, ...]
    ages_ns: tuple[int, ...]
    claim_metadata: object
    evidence_metadata: Metadata
    record_channel: str


@dataclass(frozen=True)
class _Query:
    ref: object
    proposition_refs: tuple
    label: Optional[str]
    rule_key: Optional[str]
    kind: Optional[str]
    polarity: Optional[str]
    region: object
    actor: object
    unresolved: bool
    target: Optional[int]
    metadata: object
    channel: str
    frame: Optional[str] = None


def _queries(claims, rules):
    if hasattr(claims, 'propositions'):
        fields = {p.field: p for p in claims.propositions}
        relation = fields['relation'].value if 'relation' in fields else None
        offset = fields['time'].value if 'time' in fields else None
        resolution = claims.resolution
        yield _Query(
            claims.request_id, tuple(p.id for p in claims.propositions),
            relation.label if relation else None,
            (relation.rule or relation.label) if relation else None,
            relation.kind if relation else None,
            relation.polarity if relation else None,
            resolution.region_id if resolution else None, claims.actor_id,
            bool(len(resolution.candidates) > 1 if resolution else False)
            or bool('actor' in fields and fields['actor'].value and
                    claims.actor_id is None and
                    (resolution is None or resolution.region_id is None)),
            claims.t0 + offset if type(offset) is int else None,
            Metadata(claims.run_id, claims.split, claims.source_version,
                     claims.tolerances), claims.record_channel, claims.frame_id)
    elif hasattr(claims, 'claims'):
        for item in claims.claims:
            yield _Query(
                (claims.t0, item.horizon, item.label), (), item.label,
                item.label, item.kind, 'affirmed',
                rules.compact_regions.get(item.label), None, False,
                claims.t0 + item.horizon * NS, claims.metadata,
                claims.record_channel)
    else:
        for batch in claims:
            yield from _queries(batch, rules)


def _decision(query, snapshot, rule):
    if (rule is None or query.unresolved or query.target is None
            or query.target < 0 or (query.region is None and query.actor is None)
            or (rule.actor_required and query.actor is None)
            or query.kind not in ('observation', 'prediction')
            or query.polarity not in ('affirmed', 'negated')
            or (query.frame is not None and snapshot.frame_id is not None
                and query.frame != snapshot.frame_id)):
        return Status.UNKNOWN, None, ()

    prediction = query.kind == 'prediction' or query.target > snapshot.t_decision
    matched = tuple(
        row for row in snapshot.rows
        if row.predicate == rule.predicate and row.region_id == query.region
        and row.actor_id == query.actor and row.target_ns == query.target
        and row.prediction == prediction and row.measured_ns <= snapshot.t_decision
        and row.measured_ns <= row.target_ns
    )
    families = defaultdict(set)
    has_fresh = False
    expected = query.polarity == 'affirmed'
    for row in matched:
        if max(row.age_floor_ns, snapshot.t_decision - row.measured_ns) > rule.max_age_ns:
            continue
        has_fresh = True
        if row.truth is None:
            continue
        if row.truth is rule.absence_when and row.visible is not True:
            continue
        families[row.family].add(row.truth == expected)

    directions = set().union(*families.values())
    if not directions:
        status = Status.STALE if matched and not has_fresh else Status.UNKNOWN
        return status, None, matched
    # Each family has one unit of weight, including internally disputed families.
    score = sum(sum(votes) / len(votes) for votes in families.values()) / len(families)
    if len(directions) == 2:
        return Status.CONFLICT, score, matched
    return (Status.SUPPORTED if True in directions else Status.CONTRADICTED,
            score, matched)


def _probability(value):
    if not isfinite(value) or not 0 <= value <= 1:
        raise ValueError('expected probability in [0, 1]')
    return float(value)


def ground(claims, snapshot, rules):
    """Ground a ClaimSet, HorizonClaims, or iterable of those batches.

    Confidence is the calibrated probability that the claim is true. The
    optional calibrator must be fitted on a separate calibration split.
    Paths without a directional vote have neither score nor confidence.
    """
    if type(snapshot.t_decision) is not int or snapshot.t_decision < 0:
        raise ValueError('invalid decision timestamp')
    results = []
    for query in _queries(claims, rules):
        status, score, rows = _decision(query, snapshot,
                                        rules.by_label.get(query.rule_key))
        confidence = None
        if score is not None and rules.calibrate is not None:
            confidence = _probability(rules.calibrate(score))
        results.append(GroundedClaim(
            query.ref, query.proposition_refs, query.label, query.region,
            query.actor, query.target, status, score, confidence, rows,
            tuple(max(row.age_floor_ns, snapshot.t_decision - row.measured_ns) for row in rows),
            query.metadata, snapshot.metadata, query.channel))
    return results


@dataclass(frozen=True)
class ReliabilityBin:
    lower: float
    upper: float
    count: int
    mean_confidence: float
    observed_frequency: float


@dataclass(frozen=True)
class Validation:
    metadata: Metadata
    status_matrix: tuple
    reliability: tuple[ReliabilityBin, ...]
    brier: Optional[float]
    ece: Optional[float]


def validate(labeled_results, metadata, *, bins=10):
    """Return a status-by-truth matrix and reliability plot coordinates.

    Each item is (GroundedClaim, independently labeled claim truth).
    Reliability bins include calibrated results only.
    """
    if type(bins) is not int or bins < 1:
        raise ValueError('expected positive bin count')
    counts = Counter()
    groups = defaultdict(list)
    squared_error = 0.0
    total = 0
    for result, truth in labeled_results:
        if type(truth) is not bool:
            raise ValueError('expected boolean reference truth')
        counts[result.status, truth] += 1
        if result.confidence is None:
            continue
        confidence = _probability(result.confidence)
        groups[min(int(confidence * bins), bins - 1)].append((confidence, truth))
        squared_error += (confidence - truth) ** 2
        total += 1
    reliability = tuple(
        ReliabilityBin(index / bins, (index + 1) / bins, len(items),
                       sum(p for p, _ in items) / len(items),
                       sum(y for _, y in items) / len(items))
        for index, items in sorted(groups.items())
    )
    matrix = tuple((status, counts[status, False], counts[status, True])
                   for status in Status)
    return Validation(metadata, matrix, reliability,
                      squared_error / total if total else None,
                      sum(b.count * abs(b.mean_confidence - b.observed_frequency)
                          for b in reliability) / total if total else None)
