"""src/taudrive/semantics/compact.py

Pure Python reference head. Times are integer nanoseconds. Only explicitly
provided historical features are available to the inference path.
"""
from dataclasses import dataclass, field
from math import exp, isfinite, log, tanh
from random import Random
from time import perf_counter_ns
from typing import Callable, Optional

HORIZONS = (0, 1, 2, 3, 4)
NS = 1_000_000_000


@dataclass(frozen=True)
class Metadata:
    run_id: str
    split: str
    source_version: str
    tolerances: tuple[tuple[str, float], ...] = ()


@dataclass(frozen=True)
class Sample:
    time_ns: int
    features: tuple[float, ...]


@dataclass(frozen=True)
class Target:
    horizon: int
    label: Optional[str] = None
    valid: bool = False
    origin: str = 'missing'
    source_id: Optional[str] = None
    confidence: float = 1.0


@dataclass(frozen=True)
class HorizonClaim:
    horizon: int
    kind: str
    label: str
    probabilities: tuple[float, ...]
    confidence: float
    latency_ns: int
    selection_effect: Optional[float]


@dataclass(frozen=True)
class HorizonClaims:
    t0: int
    claims: tuple[HorizonClaim, ...]
    metadata: Metadata
    classes: tuple[str, ...]
    trained: bool
    record_channel: str = 'compact'


@dataclass(frozen=True)
class Loss:
    classification: float
    confidence: float
    count: int

    @property
    def total(self):
        return self.classification + self.confidence


@dataclass(frozen=True)
class VisualHistory:
    samples: tuple[Sample, ...]
    model: 'CompactHead'


@dataclass(frozen=True)
class Example:
    scene_id: str
    history: VisualHistory
    ego: Sample
    route: Sample
    targets: tuple[Target, ...]


def make_targets(records):
    """Build ordered targets. Human annotations take precedence over teachers.

    Each record is a Target. Invalid teacher records preserve provenance but
    contribute no supervision. Missing horizons remain explicitly masked.
    """
    slots = {}
    priority = {'teacher': 0, 'human': 1}
    for item in records:
        if type(item.horizon) is not int or item.horizon not in HORIZONS:
            raise ValueError('horizon must be an integer from 0 to 4')
        if item.origin not in priority or not item.source_id:
            raise ValueError('annotation provenance required')
        old = slots.get(item.horizon)
        if old is not None:
            if old.origin == item.origin:
                raise ValueError('duplicate annotation at horizon')
            if priority[old.origin] > priority[item.origin]:
                continue
        slots[item.horizon] = item
    return tuple(slots.get(h, Target(h)) for h in HORIZONS)


def target_from_claim(claim, *, valid, confidence=1.0, origin='teacher'):
    """Adapt an M04 ClaimSet without importing or invoking a teacher.

    The caller supplies the source quality decision. Unavailable drafts
    without a time proposition should be omitted from make_targets.
    """
    fields = {p.field: p for p in claim.propositions}
    offset = fields['time'].value
    if type(offset) is not int or offset % NS or offset // NS not in HORIZONS:
        raise ValueError('unsupported claim offset')
    relation = fields.get('relation')
    label = relation.value.label if relation else None
    return Target(offset // NS, label, bool(valid and relation and label),
                  origin, relation.id if relation else claim.request_id, confidence)


def split_scenes(examples, assignments):
    """Use an injected scene-to-split manifest for every frame in a scene."""
    groups = {}
    for example in examples:
        split = assignments[example.scene_id]
        if split not in ('train', 'validation', 'test'):
            raise ValueError('invalid split')
        groups.setdefault(split, []).append(example)
    return {key: tuple(value) for key, value in groups.items()}


def _ordered(items):
    if len(items) != 5 or any(type(x.horizon) is not int or x.horizon != h
                              for h, x in enumerate(items)):
        raise ValueError('expected horizons in explicit 0 through 4 order')


def _supervision(target, classes):
    if not target.valid:
        return None
    if target.label not in classes or not 0 <= target.confidence <= 1:
        raise ValueError('invalid active supervision')
    return classes.index(target.label), target.confidence


def masked_loss(output, targets):
    _ordered(output.claims)
    _ordered(targets)
    classification = confidence = 0.0
    count = 0
    for prediction, target in zip(output.claims, targets):
        active = _supervision(target, output.classes)
        if active is None:
            continue
        index, expected = active
        classification -= log(max(prediction.probabilities[index], 1e-300))
        confidence += (prediction.confidence - expected) ** 2
        count += 1
    return Loss(classification / max(count, 1), confidence / max(count, 1), count)


def _vector(sample, width):
    values = tuple(float(x) for x in sample.features)
    if len(values) != width or not all(map(isfinite, values)):
        raise ValueError('feature width or value is invalid')
    return values


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


class CompactHead:
    """Small trainable projection, horizon embeddings and two output heads.

    A newly initialized instance is explicitly marked untrained. The injected
    selector receives only the horizon and its probability vector, returning
    a scalar selection score. Effects are relative to a uniform distribution.
    """
    def __init__(self, classes, dimensions, metadata, *, width=8, seed=0,
                 clock: Callable[[], int] = perf_counter_ns, selector=None):
        self.classes = tuple(classes)
        self.dimensions = tuple(dimensions)
        if (len(self.classes) < 2 or len(set(self.classes)) != len(self.classes)
                or any(not isinstance(c, str) or not c for c in self.classes)):
            raise ValueError('distinct class names required')
        if len(self.dimensions) != 3 or any(type(n) is not int or n < 1
                                           for n in (*self.dimensions, width)):
            raise ValueError('positive visual, ego, route and hidden widths required')
        self.metadata = metadata
        self.width = width
        self.clock = clock
        self.selector = selector
        self.steps = 0
        rng = Random(seed)
        def matrix(rows, cols):
            return [[rng.uniform(-0.25, 0.25) for _ in range(cols)]
                    for _ in range(rows)]
        self.projection = matrix(width, sum(self.dimensions))
        self.embeddings = matrix(5, width)
        self.classifier = matrix(len(self.classes), width)
        self.confidence_head = matrix(1, width)[0]

    def _features(self, history, ego, route):
        if history.model is not self:
            raise ValueError('history belongs to another model')
        if type(ego.time_ns) is not int or type(route.time_ns) is not int:
            raise ValueError('integer timestamps required')
        if route.time_ns > ego.time_ns:
            raise ValueError('future route unavailable')
        visual_width, ego_width, route_width = self.dimensions
        total = [0.0] * visual_width
        count = 0
        previous = None
        for sample in history.samples:
            timestamp = sample.time_ns
            if type(timestamp) is not int or timestamp > ego.time_ns:
                raise ValueError('future or invalid visual timestamp')
            if previous is not None and timestamp <= previous:
                raise ValueError('history must be strictly chronological')
            previous = timestamp
            values = _vector(sample, visual_width)
            total = [a + b for a, b in zip(total, values)]
            count += 1
        if not count:
            raise ValueError('empty visual history')
        return (tuple(x / count for x in total) + _vector(ego, ego_width)
                + _vector(route, route_width))

    def _forward(self, x, h):
        hidden = tuple(tanh(_dot(row, x) + bias)
                       for row, bias in zip(self.projection, self.embeddings[h]))
        logits = [_dot(row, hidden) for row in self.classifier]
        peak = max(logits)
        scores = [exp(value - peak) for value in logits]
        denom = sum(scores)
        probabilities = tuple(value / denom for value in scores)
        z = _dot(self.confidence_head, hidden)
        confidence = 1 / (1 + exp(-z)) if z >= 0 else exp(z) / (1 + exp(z))
        return hidden, probabilities, confidence

    def train_step(self, example, *, learning_rate=0.05):
        if self.metadata.split != 'train':
            raise ValueError('training requires train metadata')
        if not isfinite(learning_rate) or learning_rate <= 0:
            raise ValueError('positive finite learning rate required')
        _ordered(example.targets)
        active = [(t.horizon, _supervision(t, self.classes))
                  for t in example.targets if t.valid]
        if not active:
            return Loss(0.0, 0.0, 0)
        x = self._features(example.history, example.ego, example.route)
        before = masked_loss(infer_horizons(example.history, example.ego, example.route),
                             example.targets)
        rate = learning_rate / len(active)
        # Accumulate gradients against a single parameter snapshot.
        dp = [[0.0] * len(x) for _ in range(self.width)]
        dc = [[0.0] * self.width for _ in self.classes]
        dq = [0.0] * self.width
        de = {}
        for h, (index, expected) in active:
            hidden, probabilities, confidence = self._forward(x, h)
            logits_grad = [p - float(k == index) for k, p in enumerate(probabilities)]
            q_grad = 2 * (confidence - expected) * confidence * (1 - confidence)
            de[h] = []
            for j, value in enumerate(hidden):
                grad = (sum(g * row[j] for g, row in zip(logits_grad, self.classifier))
                        + q_grad * self.confidence_head[j]) * (1 - value * value)
                de[h].append(grad)
                for i, feature in enumerate(x):
                    dp[j][i] += grad * feature
                for k, g in enumerate(logits_grad):
                    dc[k][j] += g * value
                dq[j] += q_grad * value
        def update(row, gradient):
            for i, g in enumerate(gradient):
                row[i] -= rate * g
        for row, gradient in zip(self.projection, dp):
            update(row, gradient)
        for row, gradient in zip(self.classifier, dc):
            update(row, gradient)
        update(self.confidence_head, dq)
        for h, gradient in de.items():
            update(self.embeddings[h], gradient)
        self.steps += 1
        return before

    def weight_summary(self):
        rows = self.projection + self.embeddings + self.classifier + [self.confidence_head]
        return {'metadata': self.metadata, 'steps': self.steps, 'trained': self.steps > 0,
                'parameter_count': sum(map(len, rows)),
                'l2_norm': sum(v * v for row in rows for v in row) ** 0.5}


def infer_horizons(visual_history, ego, route):
    """Infer a present observation and four predictions without teacher access."""
    model = visual_history.model
    x = model._features(visual_history, ego, route)
    claims = []
    uniform = (1 / len(model.classes),) * len(model.classes)
    for h in HORIZONS:
        start = model.clock()
        _, probabilities, confidence = model._forward(x, h)
        label = model.classes[max(range(len(probabilities)), key=probabilities.__getitem__)]
        elapsed = model.clock() - start
        if elapsed < 0:
            raise ValueError('clock must be monotonic')
        effect = None
        if model.selector is not None:
            effect = model.selector(h, probabilities) - model.selector(h, uniform)
        claims.append(HorizonClaim(h, 'observation' if h == 0 else 'prediction',
                                   label, probabilities, confidence, elapsed, effect))
    return HorizonClaims(ego.time_ns, tuple(claims), model.metadata,
                         model.classes, model.steps > 0)


def training_manifest(examples, assignments, metadata):
    groups = split_scenes(examples, assignments)
    records = []
    for split, group in groups.items():
        for example in group:
            _ordered(example.targets)
            records.append({'scene_id': example.scene_id, 'split': split,
                            't0': example.ego.time_ns,
                            'mask': tuple(t.valid for t in example.targets),
                            'provenance': tuple((t.origin, t.source_id) for t in example.targets)})
    return {'metadata': metadata, 'records': tuple(records)}


def calibration(pairs, metadata, *, bins=10):
    """Return per-horizon accuracy, confidence ECE and measured head costs."""
    if type(bins) is not int or bins < 1:
        raise ValueError('positive bin count required')
    rows = [[] for _ in HORIZONS]
    for output, targets in pairs:
        if not output.trained:
            raise ValueError('untrained output cannot enter evaluation')
        if output.metadata != metadata:
            raise ValueError('evaluation metadata mismatch')
        _ordered(output.claims)
        _ordered(targets)
        for claim, target in zip(output.claims, targets):
            if _supervision(target, output.classes) is not None:
                rows[claim.horizon].append((claim, int(claim.label == target.label)))
    report = []
    for h, row in enumerate(rows):
        count = len(row)
        buckets = [[] for _ in range(bins)]
        for claim, correct in row:
            buckets[min(bins - 1, int(claim.confidence * bins))].append(
                claim.confidence - correct)
        effects = [c.selection_effect for c, _ in row if c.selection_effect is not None]
        report.append({'horizon': h, 'count': count,
                       'accuracy': sum(y for _, y in row) / count if count else None,
                       'ece': sum(abs(sum(b)) for b in buckets) / count if count else None,
                       'mean_latency_ns': sum(c.latency_ns for c, _ in row) / count if count else None,
                       'mean_selection_effect': sum(effects) / len(effects) if effects else None})
    return {'metadata': metadata, 'horizons': tuple(report)}
