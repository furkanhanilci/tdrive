"""Manifest-driven evaluation with injected, version-specific scorers.

Each manifest row is one run. Success uses all supported expected runs as
its denominator, including missing and crashed runs. Metric means use only
scored runs and include a separate denominator for each metric. Published
references are supplied as opaque rows and retained separately.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from math import fsum, isfinite
from random import Random
from typing import Callable, Mapping


@dataclass(frozen=True)
class Run:
    run_id: str
    dataset: str
    source_version: str
    split: str
    method: str
    route: str
    seed: int
    cluster: str | None = None
    unsupported_reason: str | None = None


@dataclass(frozen=True)
class Prediction:
    payload: object = None
    failure_reason: str | None = None


@dataclass(frozen=True)
class Score:
    success: bool
    metrics: Mapping[str, float] = field(default_factory=dict)


class EvaluationFailure(Exception):
    """An injected scorer could not evaluate an individual run."""


@dataclass(frozen=True)
class Protocol:
    # Keys identify the dataset and source version. Cache keys add the split.
    evaluators: Mapping[tuple[str, str], Callable[[Run, object, dict], Score]]
    tolerances: Mapping[str, float] = field(default_factory=dict)
    comparisons: tuple[tuple[str, str], ...] = ()
    published: tuple[Mapping[str, object], ...] = ()
    bootstrap_samples: int = 1000
    bootstrap_seed: int = 0


@dataclass(frozen=True)
class Metrics:
    rows: tuple[dict, ...]
    summaries: tuple[dict, ...]
    comparisons: tuple[dict, ...]
    unexpected_predictions: tuple[str, ...]
    published: tuple[dict, ...]
    tolerances: dict[str, float]


def _summarize(group, rows):
    statuses = Counter(row['status'] for row in rows)
    completed = [row for row in rows if row['status'] == 'completed']
    successes = sum(row['success'] for row in completed)
    denominator = len(rows) - statuses['unsupported']
    values = defaultdict(list)
    for row in completed:
        for name, value in row['metrics'].items():
            values[name].append(value)
    return dict(
        group=group, expected=len(rows), found=sum(row['found'] for row in rows),
        completed=len(completed), missing=statuses['missing'],
        crashed=statuses['crashed'], unsupported=statuses['unsupported'],
        successes=successes, success_denominator=denominator,
        success_rate=successes / denominator if denominator else None,
        reasons=dict(Counter((row['status'], row['reason']) for row in rows
                             if row['reason'] is not None)),
        metric_means={name: fsum(scores) / len(scores) for name, scores in values.items()},
        metric_denominators={name: len(scores) for name, scores in values.items()},
    )


def _interval(clusters, protocol):
    if len(clusters) < 2 or protocol.bootstrap_samples == 0:
        return None
    rng = Random(protocol.bootstrap_seed)
    # Resample cluster totals and counts together to retain a pair-weighted mean.
    totals = [(fsum(values), len(values)) for values in clusters.values()]
    draws = []
    for _ in range(protocol.bootstrap_samples):
        sample = rng.choices(totals, k=len(totals))
        draws.append(fsum(total for total, _ in sample) / sum(count for _, count in sample))
    draws.sort()
    last = len(draws) - 1
    return draws[round(last * 0.025)], draws[round(last * 0.975)]


def _compare(scope, left_method, right_method, left, right, protocol):
    eligible = 0
    exclusions = []
    deltas = defaultdict(lambda: defaultdict(list))
    for key in sorted(left.keys() | right.keys()):
        a, b = left.get(key), right.get(key)
        reasons = tuple(
            (method, 'not_expected' if row is None else row['status'],
             None if row is None else row['reason'])
            for method, row in ((left_method, a), (right_method, b))
            if row is None or row['status'] != 'completed'
        )
        if reasons:
            exclusions.append((key, reasons))
            continue
        if a['cluster'] != b['cluster']:
            exclusions.append((key, (('pair', 'cluster_mismatch', None),)))
            continue
        eligible += 1
        cluster = a['cluster']
        deltas['success'][cluster].append(int(b['success']) - int(a['success']))
        for name in sorted(a['metrics'].keys() & b['metrics'].keys()):
            deltas['metric:' + name][cluster].append(b['metrics'][name] - a['metrics'][name])
    estimates = {}
    for name, clusters in deltas.items():
        count = sum(map(len, clusters.values()))
        estimates[name] = dict(
            pairs=count, clusters=len(clusters),
            mean_delta=fsum(value for values in clusters.values() for value in values) / count,
            ci95=_interval(clusters, protocol),
        )
    return dict(scope=scope, left=left_method, right=right_method,
                expected_pairs=len(left.keys() | right.keys()), eligible_pairs=eligible,
                exclusions=tuple(exclusions), estimates=estimates)


def evaluate(manifest, predictions, protocol):
    """Evaluate Run rows with predictions keyed by run ID.

    Comparisons are right minus left, within dataset, version and split.
    Each scorer can bind its benchmark configuration when injected.
    """
    if type(protocol.bootstrap_samples) is not int or protocol.bootstrap_samples < 0:
        raise ValueError('bootstrap_samples must be a nonnegative integer')
    tolerances = dict(protocol.tolerances)
    if any(not isfinite(value) or value < 0 for value in tolerances.values()):
        raise ValueError('tolerances must be finite and nonnegative')
    manifest = tuple(manifest)
    expected_ids = set()
    expected_pairs = set()
    for run in manifest:
        pair = (run.dataset, run.source_version, run.split, run.method, run.route, run.seed)
        if run.run_id in expected_ids or pair in expected_pairs:
            raise ValueError('duplicate expected run identity')
        expected_ids.add(run.run_id)
        expected_pairs.add(pair)

    caches = defaultdict(dict)
    groups = defaultdict(list)
    by_scope = defaultdict(lambda: defaultdict(dict))
    rows = []
    for run in manifest:
        version = (run.dataset, run.source_version)
        scope = (*version, run.split)
        scorer = protocol.evaluators.get(version)
        found = run.run_id in predictions
        score = None
        if run.unsupported_reason is not None or scorer is None:
            status = 'unsupported'
            reason = run.unsupported_reason if run.unsupported_reason is not None else 'evaluator_unavailable'
        elif not found:
            status, reason = 'missing', 'prediction_missing'
        else:
            prediction = predictions[run.run_id]
            if prediction.failure_reason is not None:
                status, reason = 'crashed', prediction.failure_reason
            else:
                try:
                    score = scorer(run, prediction.payload, caches[scope])
                except EvaluationFailure as exc:
                    status, reason = 'crashed', str(exc) or 'evaluation_failed'
                else:
                    if not isinstance(score, Score) or type(score.success) is not bool:
                        raise ValueError('scorer must return a Score with boolean success')
                    if any(type(value) not in (int, float) or not isfinite(value)
                           for value in score.metrics.values()):
                        raise ValueError('score metrics must be finite numbers')
                    status, reason = 'completed', None
        row = dict(
            run_id=run.run_id, dataset=run.dataset, source_version=run.source_version,
            split=run.split, method=run.method, route=run.route, seed=run.seed,
            cluster=run.route if run.cluster is None else run.cluster,
            found=found, status=status, reason=reason,
            success=None if score is None else score.success,
            metrics={} if score is None else dict(score.metrics),
        )
        rows.append(row)
        groups[(*scope, run.method)].append(row)
        by_scope[scope][run.method][(run.route, run.seed)] = row

    comparisons = []
    for scope, methods in sorted(by_scope.items()):
        for left, right in protocol.comparisons:
            if left in methods or right in methods:
                comparisons.append(_compare(scope, left, right, methods.get(left, {}),
                                            methods.get(right, {}), protocol))
    return Metrics(
        rows=tuple(rows),
        summaries=tuple(_summarize(group, group_rows) for group, group_rows in sorted(groups.items())),
        comparisons=tuple(comparisons),
        unexpected_predictions=tuple(sorted(predictions.keys() - expected_ids)),
        published=tuple(dict(row) for row in protocol.published),
        tolerances=tolerances,
    )


def interquartile_mean(values) -> float:
    """RLiable Interquartile Mean (IQM): mean of the middle 50% of finite values."""
    arr = sorted(float(v) for v in values if isfinite(float(v)))
    if not arr:
        raise ValueError("interquartile_mean requires at least one finite value")
    n = len(arr)
    lo = int(0.25 * n)
    hi = max(lo + 1, int(0.75 * n))
    mid = arr[lo:hi]
    return fsum(mid) / len(mid)


def holm_bonferroni(p_values: Mapping[str, float]) -> dict[str, float]:
    """Holm-Bonferroni step-down adjusted p-values (06_Deneyler.md §5)."""
    items = sorted(((k, float(v)) for k, v in p_values.items()), key=lambda kv: kv[1])
    m = len(items)
    adjusted: dict[str, float] = {}
    running_max = 0.0
    for idx, (name, p) in enumerate(items):
        adj = min(1.0, max(running_max, p * (m - idx)))
        running_max = adj
        adjusted[name] = adj
    return adjusted
