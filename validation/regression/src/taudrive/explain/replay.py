"""Fixed-input counterfactual replay for M18.

ReplayTrace binds an M17 decision to a materialized pre-decision checkpoint,
its recorded outcome, and an injected policy runner. The runner is called as
run(checkpoint, rng_state) and must restore its state from those arguments on
 each call. It returns an Outcome whose numeric paths and commands use stable
units and layouts across both runs. All results are in memory for M19.
"""
from copy import deepcopy
from dataclasses import dataclass, replace
from math import fsum, isclose, isfinite
from typing import Callable

from taudrive.trace.events import DecisionTrace


@dataclass(frozen=True)
class Claim:
    key: str
    status: str


@dataclass(frozen=True)
class Checkpoint:
    gru: object
    candidates: tuple
    candidate_order: tuple[str, ...]
    mask: tuple[bool, ...]
    evidence: object
    claims: tuple[Claim, ...]
    seed: int
    policy_version: str


@dataclass(frozen=True)
class Intervention:
    claim_id: str
    # None masks the claim. A string replaces its status.
    status: str | None = None


@dataclass(frozen=True)
class Outcome:
    distribution: tuple[float, ...]
    selection: str | None
    path: tuple[tuple[float, ...], ...]
    correction: tuple[float, ...]
    accepted: bool
    rejection_reason: str | None
    alternative: str | None
    command: tuple[float, ...] | None


@dataclass(frozen=True)
class ReplayTrace:
    decision: DecisionTrace
    checkpoint: Checkpoint
    recorded: Outcome
    run: Callable[[Checkpoint, object], Outcome]
    abs_tol: float = 1e-9
    rel_tol: float = 0.0


@dataclass(frozen=True)
class EffectRecord:
    decision: DecisionTrace
    run_id: str
    split: str
    source_version: str
    policy_version: str
    candidate_order: tuple[str, ...]
    abs_tol: float
    rel_tol: float
    intervention: Intervention
    recorded: Outcome
    baseline: Outcome | None = None
    counterfactual: Outcome | None = None
    exclusion_reason: str | None = None
    distribution_delta: tuple[float, ...] | None = None
    total_variation: float | None = None
    changed_layers: tuple[str, ...] | None = None
    proposal_changed: bool | None = None
    command_changed: bool | None = None

    @property
    def included(self):
        return self.exclusion_reason is None


class ReplayUnavailable(Exception):
    """The runner could not restore a required input or policy version."""


_LAYERS = ('distribution', 'selection', 'path', 'correction', 'accepted',
           'rejection_reason', 'alternative', 'command')
_NUMERIC_LAYERS = {'distribution', 'path', 'correction', 'command'}


def _numeric_match(left, right, trace):
    if left is None or right is None:
        return left is right
    if isinstance(left, tuple) or isinstance(right, tuple):
        return (isinstance(left, tuple) and isinstance(right, tuple)
                and len(left) == len(right)
                and all(_numeric_match(a, b, trace) for a, b in zip(left, right)))
    return isclose(left, right, abs_tol=trace.abs_tol, rel_tol=trace.rel_tol)


def _matches(layer, left, right, trace):
    a, b = getattr(left, layer), getattr(right, layer)
    if layer in _NUMERIC_LAYERS:
        return _numeric_match(a, b, trace)
    return a == b


def _validate_outcome(outcome, checkpoint):
    if not isinstance(outcome, Outcome):
        raise ValueError('runner must return an Outcome')
    probabilities = outcome.distribution
    if (not isinstance(probabilities, tuple)
            or len(probabilities) != len(checkpoint.candidate_order)
            or any(type(p) not in (int, float) or not 0 <= p <= 1
                   for p in probabilities)
            or not isclose(fsum(probabilities), 1.0, abs_tol=1e-12, rel_tol=0.0)):
        raise ValueError('invalid selection distribution')
    if any(p and not enabled for p, enabled in zip(probabilities, checkpoint.mask)):
        raise ValueError('probability assigned to masked candidate')
    if outcome.selection is not None and outcome.selection not in {
        key for key, enabled in zip(checkpoint.candidate_order, checkpoint.mask) if enabled
    }:
        raise ValueError('selection must name an enabled candidate')
    if type(outcome.accepted) is not bool or (not outcome.accepted and not outcome.rejection_reason):
        raise ValueError('invalid physical acceptance outcome')
    for name in ('rejection_reason', 'alternative'):
        value = getattr(outcome, name)
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError('invalid ' + name)
    vectors = [outcome.correction]
    if not isinstance(outcome.path, tuple):
        raise ValueError('path must contain an ordered tuple of rows')
    vectors.extend(outcome.path)
    if outcome.command is not None:
        vectors.append(outcome.command)
    for vector in vectors:
        if not isinstance(vector, tuple) or any(
            type(value) not in (int, float) or not isfinite(value) for value in vector
        ):
            raise ValueError('expected a finite numeric vector')
    return outcome


def replay(trace, intervention, rng_state):
    """Verify the baseline, then measure one claim intervention at fixed input."""
    checkpoint = deepcopy(trace.checkpoint)
    order = checkpoint.candidate_order
    if (len(set(order)) != len(order) or len(checkpoint.candidates) != len(order)
            or len(checkpoint.mask) != len(order)
            or any(type(enabled) is not bool for enabled in checkpoint.mask)):
        raise ValueError('invalid candidate checkpoint')
    if any(type(tol) not in (int, float) or not isfinite(tol) or tol < 0
           for tol in (trace.abs_tol, trace.rel_tol)):
        raise ValueError('tolerances must be finite and nonnegative')
    claim_ids = tuple(claim.key for claim in checkpoint.claims)
    if len(set(claim_ids)) != len(claim_ids):
        raise ValueError('duplicate claim identity')
    if intervention.claim_id not in claim_ids:
        raise ValueError('unknown claim: ' + intervention.claim_id)
    if intervention.status is not None and not isinstance(intervention.status, str):
        raise ValueError('claim status must be a string or None')

    metadata = trace.decision.metadata
    recorded = deepcopy(_validate_outcome(trace.recorded, checkpoint))
    result = EffectRecord(
        decision=trace.decision, run_id=metadata['run_id'], split=metadata['split'],
        source_version=metadata['source_version'], policy_version=checkpoint.policy_version,
        candidate_order=order, abs_tol=trace.abs_tol, rel_tol=trace.rel_tol,
        intervention=intervention, recorded=recorded,
    )
    frozen_rng = deepcopy(rng_state)

    def evaluate(state):
        outcome = trace.run(deepcopy(state), deepcopy(frozen_rng))
        return deepcopy(_validate_outcome(outcome, checkpoint))

    try:
        baseline = evaluate(checkpoint)
    except (ReplayUnavailable, ValueError) as exc:
        return replace(result, exclusion_reason=f'baseline: {exc}')
    result = replace(result, baseline=baseline)
    for layer in _LAYERS:
        if not _matches(layer, recorded, baseline, trace):
            return replace(result, exclusion_reason=f'baseline mismatch: {layer}')

    index = claim_ids.index(intervention.claim_id)
    claims = checkpoint.claims
    replacement = () if intervention.status is None else (
        replace(claims[index], status=intervention.status),
    )
    modified = replace(checkpoint, claims=claims[:index] + replacement + claims[index + 1:])
    try:
        counterfactual = evaluate(modified)
    except (ReplayUnavailable, ValueError) as exc:
        return replace(result, exclusion_reason=f'counterfactual: {exc}')
    delta = tuple(after - before for before, after in
                  zip(baseline.distribution, counterfactual.distribution))
    changed = tuple(layer for layer in _LAYERS
                    if not _matches(layer, baseline, counterfactual, trace))
    return replace(
        result, counterfactual=counterfactual, distribution_delta=delta,
        total_variation=0.5 * fsum(map(abs, delta)), changed_layers=changed,
        proposal_changed=any(layer in changed for layer in ('selection', 'path', 'correction')),
        command_changed='command' in changed,
    )
