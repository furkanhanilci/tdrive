"""M11: in-memory recurrent, risk-aware candidate selection.

Standard-library reference implementation. The scalar GRU and linear heads
are deliberately small. Inject a random draw, event consumer and evidence
association function through Selector. No simulator or tensor backend is used.
"""
from dataclasses import dataclass, field, replace
from math import exp, fsum, isfinite, log, tanh
from random import random
from typing import Callable, Mapping


FEATURES = ('progress', 'route_deviation', 'clearance', 'uncertainty',
            'lateral_acceleration', 'curvature', 'jerk', 'tracking')
WIDTH = len(FEATURES) + 4


def _number(value):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError('finite numeric value required')
    return float(value)


def _dot(left, right):
    if len(left) != len(right):
        raise ValueError('incompatible vector dimensions')
    return _number(fsum(a * b for a, b in zip(left, right)))


def _sigmoid(value):
    if value >= 0:
        return 1.0 / (1.0 + exp(-value))
    e = exp(value)
    return e / (1.0 + e)


def _softmax(values):
    if not values:
        raise ValueError('empty distribution')
    peak = max(values)
    weights = tuple(exp(v - peak) for v in values)
    total = fsum(weights)
    return tuple(w / total for w in weights)


@dataclass(frozen=True)
class Metadata:
    run_id: str = 'synthetic'
    split: str = 'train'
    source_version: str = 'reference-v1'
    tolerances: tuple = (('atol', 1e-9), ('rtol', 1e-9))

    def __post_init__(self):
        if any(not isinstance(v, str) or not v.strip() for v in
               (self.run_id, self.split, self.source_version)):
            raise ValueError('missing provenance')
        for name, value in self.tolerances:
            if not name or _number(value) < 0:
                raise ValueError('invalid tolerance')


@dataclass(frozen=True)
class Feedback:
    tracking: float = 0.0
    intervention: float = 0.0
    episode_start: bool = False
    cycle_cost: float = 0.0
    metadata: Metadata = field(default_factory=Metadata)


@dataclass(frozen=True)
class Weights:
    version: str = 'm11-v1'
    # Input order for each GRU gate: tracking, intervention, scene, h, bias.
    update: tuple = (0.2, 0.5, 0.2, 0.1, 0.0)
    reset: tuple = (-0.1, -0.4, 0.1, 0.3, 0.0)
    proposal: tuple = (0.5, 0.8, 0.3, 0.6, 0.0)
    # Head inputs: eight standardized features, cost, attention, h, bias.
    actor: tuple = (0.2, -0.2, 0.3, -0.3, -0.1, -0.1, -0.1, -0.2,
                    -1.0, 0.5, -0.2, 0.0)
    reward: tuple = (0.5, -0.2, 0.2, -0.1, 0.0, 0.0, 0.0, -0.1,
                     -0.5, 0.2, -0.2, 0.0)
    tail: tuple = (0.0, 0.1, -0.4, 0.5, 0.1, 0.1, 0.2, 0.3,
                   0.4, -0.3, 0.5, 0.0)
    risk_weight: float = 0.5

    def __post_init__(self):
        if not self.version or _number(self.risk_weight) < 0:
            raise ValueError('invalid policy identity or risk weight')
        for name in ('update', 'reset', 'proposal', 'actor', 'reward', 'tail'):
            vector = tuple(_number(x) for x in getattr(self, name))
            if len(vector) != (5 if name in ('update', 'reset', 'proposal') else WIDTH):
                raise ValueError('invalid weight dimension')
            object.__setattr__(self, name, vector)


@dataclass(frozen=True)
class EmptySetEvent:
    decision_ns: int
    metadata: Metadata
    reason: str = 'NO_FEASIBLE_CANDIDATE'
    destination: str = 'M13'


@dataclass(frozen=True)
class Selection:
    index: int | None
    key: object
    context: tuple
    probabilities: tuple
    logp: float | None
    reward_value: float
    tail_cost_value: float
    behavior_version: str
    h_initial: float
    h_next: float
    actor_eligible: bool
    exclusion_reason: str | None
    cycle_cost: float
    metadata: Metadata
    decision_ns: int
    mask: tuple
    keys: tuple
    event: EmptySetEvent | None = None


@dataclass(frozen=True)
class Evaluation:
    probabilities: tuple
    log_probs: tuple
    vectors: tuple
    context: tuple
    reward_value: float
    tail_cost_value: float
    h_initial: float
    h_next: float
    mask: tuple
    keys: tuple


def _association(row, claim):
    actor = getattr(claim, 'actor_id', None)
    if actor is None:
        return 0.0
    return 1.0 if any(actor == getattr(m, 'track_id', None) or
                      actor == getattr(m, 'identity', None)
                      for m in getattr(row, 'modes', ())) else -1.0


def _attention(row, claims, associate):
    scores, values = [], []
    for claim in claims:
        status = getattr(claim.status, 'value', claim.status)
        polarity = {'SUPPORTED': 1.0, 'CONTRADICTED': -1.0,
                    'CONFLICT': -0.5, 'UNKNOWN': 0.0, 'STALE': 0.0}.get(status, 0.0)
        confidence = getattr(claim, 'confidence', None)
        if confidence is None:
            confidence = getattr(claim, 'support_score', None)
        confidence = 0.0 if confidence is None else _number(confidence)
        if not 0 <= confidence <= 1:
            raise ValueError('claim confidence outside [0, 1]')
        evidence = tuple(getattr(claim, 'evidence', ()))
        families = {e.family for e in evidence if getattr(e, 'visible', None) is True}
        strength = len(families) / (1.0 + len(families))
        relevance = tanh(_number(associate(row, claim)))
        scores.append(relevance + confidence + strength)
        values.append(polarity * confidence * strength * (1.0 + relevance))
    return _dot(_softmax(scores), values) if scores else 0.0


def _gru(weights, tracking, intervention, scene, h):
    inputs = (tracking, intervention, scene, h, 1.0)
    z = _sigmoid(_dot(weights.update, inputs))
    r = _sigmoid(_dot(weights.reset, inputs))
    proposal = tanh(_dot(weights.proposal, (tracking, intervention, scene, r * h, 1.0)))
    return (1.0 - z) * proposal + z * h


def _tail(weights, vector):
    x = _dot(weights.tail, vector)
    return max(x, 0.0) + log(1.0 + exp(-abs(x)))


class Selector:
    def __init__(self, weights=None, *, draw=random, emit=None, associate=_association):
        self.weights = weights if weights is not None else Weights()
        self.draw = draw
        self.events = []
        self.emit = self.events.append if emit is None else emit
        self.associate = associate

    def evaluate(self, features, claims, feedback, h):
        rows = tuple(features.rows)
        mask = tuple(features.feasible_mask)
        if len(rows) != len(mask) or any(type(v) is not bool for v in mask):
            raise ValueError('invalid feasibility mask')
        if type(feedback.episode_start) is not bool:
            raise ValueError('episode_start must be boolean')
        initial = 0.0 if feedback.episode_start or h is None else _number(h)
        tracking = 0.0 if feedback.episode_start else tanh(_number(feedback.tracking))
        intervention = 0.0 if feedback.episode_start else tanh(_number(feedback.intervention))
        claims = tuple(claims)
        keys = tuple(row.key for row in rows)
        encoded = {}
        for i, (row, allowed) in enumerate(zip(rows, mask)):
            if not allowed:
                continue
            if not row.feasible or row.cost is None:
                raise ValueError('mask admits an infeasible or unscored row')
            base = tuple(tanh(_number(row.standardized.get(name, 0.0))) for name in FEATURES)
            cost = tanh(_number(row.cost))
            attention = _attention(row, claims, self.associate)
            encoded[i] = base + (cost, attention)
        scene = (fsum(v[9] - v[8] for v in encoded.values()) / len(encoded)
                 if encoded else 0.0)
        next_h = _gru(self.weights, tracking, intervention, scene, initial)
        vectors = [None] * len(rows)
        logits = []
        for i, base in encoded.items():
            # Memory modulates candidate-specific uncertainty and claim support.
            vector = (base[:3] + (base[3] * (1.0 + next_h),) + base[4:9]
                      + (base[9] * (1.0 - next_h), next_h, 1.0))
            vectors[i] = vector
            logits.append(_number(_dot(self.weights.actor, vector)
                                  - self.weights.risk_weight * _tail(self.weights, vector)))
        probabilities = [0.0] * len(rows)
        log_probs = [None] * len(rows)
        if encoded:
            valid_probs = _softmax(logits)
            peak = max(logits)
            log_total = log(fsum(exp(x - peak) for x in logits))
            for i, p, x in zip(encoded, valid_probs, logits):
                probabilities[i] = p
                log_probs[i] = x - peak - log_total
            context = tuple(fsum(vectors[i][j] for i in encoded) / len(encoded)
                            for j in range(WIDTH))
        else:
            # No categorical normalization or sampling on this branch.
            context = (0.0,) * (WIDTH - 2) + (next_h, 1.0)
        return Evaluation(tuple(probabilities), tuple(log_probs), tuple(vectors), context,
                          _dot(self.weights.reward, context), _tail(self.weights, context),
                          initial, next_h, mask, keys)

    def select(self, features, claims, feedback, h):
        cost = _number(feedback.cycle_cost)
        if cost < 0:
            raise ValueError('negative cycle cost')
        result = self.evaluate(features, claims, feedback, h)
        index = None
        event = None
        if any(result.mask):
            u = _number(self.draw())
            if not 0.0 <= u < 1.0:
                raise ValueError('draw must be in [0, 1)')
            cumulative = 0.0
            for i, p in enumerate(result.probabilities):
                if p > 0.0:
                    index = i
                    cumulative += p
                    if u < cumulative:
                        break
        else:
            event = EmptySetEvent(features.decision_ns, feedback.metadata)
            self.emit(event)
        selection = Selection(
            index=index, key=None if index is None else result.keys[index],
            context=result.context, probabilities=result.probabilities,
            logp=None if index is None else result.log_probs[index],
            reward_value=result.reward_value, tail_cost_value=result.tail_cost_value,
            behavior_version=self.weights.version, h_initial=result.h_initial,
            h_next=result.h_next, actor_eligible=index is not None,
            exclusion_reason=event.reason if event else None, cycle_cost=cost,
            metadata=feedback.metadata, decision_ns=features.decision_ns,
            mask=result.mask, keys=result.keys, event=event)
        return selection, result.h_next

    def importance_ratio(self, behavior, features, claims, feedback, *,
                         old_m12_logp, new_m12_logp):
        """Replay the recorded action with M12 conditional log probabilities."""
        if not behavior.actor_eligible:
            return None
        current = self.evaluate(features, claims, feedback, behavior.h_initial)
        if (current.keys != behavior.keys or current.mask != behavior.mask or
                features.decision_ns != behavior.decision_ns or
                feedback.metadata != behavior.metadata or
                current.h_initial != behavior.h_initial):
            raise ValueError('replay state or candidate support changed')
        i = behavior.index
        if (type(i) is not int or not 0 <= i < len(current.keys) or
                not current.mask[i] or current.keys[i] != behavior.key):
            raise ValueError('invalid recorded action')
        old = _number(behavior.logp) + _number(old_m12_logp)
        new = _number(current.log_probs[i]) + _number(new_m12_logp)
        return exp(_number(new - old))

    def supervised_step(self, features, claims, feedback, h, expert_index, *,
                        learning_rate, version):
        """One cross-entropy gradient step on the ranking head, with fixed encoder."""
        if feedback.metadata.split != 'train':
            raise ValueError('supervised updates require the training split')
        rate = _number(learning_rate)
        if rate <= 0 or not version or version == self.weights.version:
            raise ValueError('positive rate and a new policy version required')
        result = self.evaluate(features, claims, feedback, h)
        if (type(expert_index) is not int or not 0 <= expert_index < len(result.mask)
                or not result.mask[expert_index]):
            raise ValueError('expert action must be feasible')
        expert = result.vectors[expert_index]
        expected = tuple(fsum(p * v[j] for p, v in zip(result.probabilities, result.vectors)
                              if v is not None) for j in range(WIDTH))
        actor = tuple(w + rate * (a - b) for w, a, b in
                      zip(self.weights.actor, expert, expected))
        self.weights = replace(self.weights, actor=actor, version=version)
        return -result.log_probs[expert_index]


def select(features, claims, feedback, h):
    """Convenience API. The returned selection carries any M13 event.

    Use a persistent Selector with emit=consumer for external event delivery.
    """
    return Selector().select(features, claims, feedback, h)


def clipped_actor_loss(ratio, reward_advantage, cost_advantage, *, risk_weight, clip=0.2):
    if ratio is None:
        return None
    ratio, risk_weight, clip = map(_number, (ratio, risk_weight, clip))
    if ratio < 0 or risk_weight < 0 or not 0 <= clip < 1:
        raise ValueError('invalid PPO parameters')
    advantage = _number(reward_advantage) - risk_weight * _number(cost_advantage)
    bounded = min(1.0 + clip, max(1.0 - clip, ratio))
    return -min(ratio * advantage, bounded * advantage)


@dataclass(frozen=True)
class ValidationReport:
    metadata: Metadata
    weights: Weights
    mask_checks: tuple
    actor_exclusions: tuple
    risk_curve: tuple


def validation_report(weights, steps, levels=(0.0, 0.5, 0.9, 0.95)):
    """Empirical upper-tail mean cost with fractional boundary mass.

    Each recorded cycle contributes equally, including empty-set cycles.
    """
    steps = tuple(steps)
    if not steps:
        raise ValueError('at least one recorded cycle required')
    metadata = steps[0].metadata
    checks, excluded, costs = [], [], []
    for step in steps:
        if step.metadata != metadata or step.behavior_version != weights.version:
            raise ValueError('mixed provenance or behavior versions')
        probs = step.probabilities
        valid = (len(probs) == len(step.mask) and
                 all(isfinite(p) and 0 <= p <= 1 and (allowed or p == 0)
                     for p, allowed in zip(probs, step.mask)) and
                 abs(fsum(probs) - float(any(step.mask))) <= 1e-9 and
                 step.actor_eligible == any(step.mask))
        checks.append((step.decision_ns, valid))
        if not step.actor_eligible:
            excluded.append((step.decision_ns, step.exclusion_reason))
        costs.append(_number(step.cycle_cost))
    costs.sort(reverse=True)
    curve = []
    for level in levels:
        alpha = _number(level)
        if not 0 <= alpha < 1:
            raise ValueError('tail level must lie in [0, 1)')
        mass = (1.0 - alpha) * len(costs)
        total = fsum(cost * min(1.0, max(0.0, mass - i))
                     for i, cost in enumerate(costs))
        curve.append((alpha, total / mass))
    return ValidationReport(metadata, weights, tuple(checks), tuple(excluded), tuple(curve))
