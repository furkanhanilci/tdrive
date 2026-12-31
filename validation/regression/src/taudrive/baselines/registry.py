"""M20 baseline adapters with injected native and shared evaluators."""
from dataclasses import dataclass, field
from math import isclose, isfinite
from typing import Callable, Mapping

from taudrive.policy.residual import Pose


BASELINE_IDS = tuple(f'N{i}' for i in range(10)) + tuple(f'C{i}' for i in range(11))
FULL_AUTOWARE_ID = 'full-autoware'
EXPERIMENTS = ('equal_k', 'equal_compute', 'same_candidate_cache')


@dataclass(frozen=True)
class BaselineSpec:
    baseline_id: str
    name: str
    source_version: str
    sensors: frozenset[str]
    cameras: frozenset[str]
    map_access: str | None
    output_kind: str
    native_horizon: float
    native_controller: str
    run_native: Callable[[Mapping[str, object], object], 'NativeResult']
    rollout: Callable[[object], tuple[Pose, ...]] | None = None
    privileged: bool = False

    def __post_init__(self):
        if self.baseline_id not in (*BASELINE_IDS, FULL_AUTOWARE_ID):
            raise ValueError('unknown baseline ID')
        if self.output_kind not in ('trajectory', 'acceleration_curvature', 'control'):
            raise ValueError('unknown output kind')
        if not self.cameras <= self.sensors:
            raise ValueError('active cameras must be declared sensors')
        if not isfinite(self.native_horizon) or self.native_horizon <= 0:
            raise ValueError('native horizon must be finite and positive')
        if self.output_kind == 'acceleration_curvature' and self.rollout is None:
            raise ValueError('acceleration and curvature require the native rollout')


@dataclass(frozen=True)
class NativeResult:
    output: object
    metrics: Mapping[str, float]
    compute: Mapping[str, float]


@dataclass(frozen=True)
class ComparisonProtocol:
    run_id: str
    split: str
    experiment: str
    horizon: float
    budget: object
    tolerances: Mapping[str, float] = field(default_factory=dict)

    def __post_init__(self):
        if self.experiment not in EXPERIMENTS:
            raise ValueError('unknown comparison experiment')
        if not isfinite(self.horizon) or self.horizon <= 0:
            raise ValueError('comparison horizon must be finite and positive')
        if any(not isfinite(value) or value < 0 for value in self.tolerances.values()):
            raise ValueError('tolerances must be finite and nonnegative')


@dataclass(frozen=True)
class SharedEvaluator:
    controller: str
    evaluate: Callable[[tuple[Pose, ...]], Mapping[str, float]]


@dataclass(frozen=True)
class AllowedInputs:
    sensors: Mapping[str, object]
    protocol: ComparisonProtocol
    maps: Mapping[str, object] = field(default_factory=dict)
    shared: SharedEvaluator | None = None


@dataclass(frozen=True)
class ComparableOutput:
    model_card: BaselineSpec
    protocol: ComparisonProtocol
    access_panel: str
    native_panel: NativeResult | None
    shared_controller: str | None
    shared_panel: Mapping[str, float] | None
    trajectory: tuple[Pose, ...] | None
    compatibility_differences: tuple[str, ...]

    @property
    def comparison_row(self):
        return {
            'baseline_id': self.model_card.baseline_id,
            'run_id': self.protocol.run_id,
            'split': self.protocol.split,
            'source_version': self.model_card.source_version,
            'experiment': self.protocol.experiment,
            'tolerances': dict(self.protocol.tolerances),
            'access_panel': self.access_panel,
            'sensors': tuple(sorted(self.model_card.sensors)),
            'cameras': tuple(sorted(self.model_card.cameras)),
            'map_access': self.model_card.map_access,
            'output_kind': self.model_card.output_kind,
            'native_horizon': self.model_card.native_horizon,
            'comparison_horizon': self.protocol.horizon,
            'native_controller': self.model_card.native_controller,
            'native_metrics': None if self.native_panel is None else dict(self.native_panel.metrics),
            'compute': None if self.native_panel is None else dict(self.native_panel.compute),
            'shared_controller': self.shared_controller,
            'shared_metrics': None if self.shared_panel is None else dict(self.shared_panel),
            'compatibility_differences': self.compatibility_differences,
        }


def adapt_baseline(spec, allowed_inputs):
    """Run the injected native protocol and score compatible Pose trajectories.

    The shared evaluator owns the shared controller and benchmark metrics. Its
    fixture context can be bound at injection time. Budget and cache identity
    travel through the protocol's budget object to the native runner.
    """
    protocol = allowed_inputs.protocol
    evaluator = allowed_inputs.shared
    panel = 'privileged' if spec.privileged or spec.map_access is not None else 'standard'
    differences = []
    missing = spec.sensors.difference(allowed_inputs.sensors)
    differences.extend(f'unsupported_sensor:{name}' for name in sorted(missing))
    if spec.map_access is not None and spec.map_access not in allowed_inputs.maps:
        differences.append(f'unsupported_map:{spec.map_access}')

    native = None
    trajectory = None
    shared_scores = None
    if not differences:
        payload = {'sensors': {name: allowed_inputs.sensors[name] for name in sorted(spec.sensors)}}
        if spec.map_access is not None:
            payload['map'] = allowed_inputs.maps[spec.map_access]
        native = spec.run_native(payload, protocol.budget)
        tolerance = protocol.tolerances.get('horizon', 0.0)
        if spec.output_kind == 'control':
            differences.append('control_only')
        if not isclose(spec.native_horizon, protocol.horizon, rel_tol=0.0, abs_tol=tolerance):
            differences.append('unsupported_horizon')
        if not differences:
            output = native.output
            if spec.output_kind == 'acceleration_curvature':
                output = spec.rollout(output)
            try:
                poses = tuple(output)
            except TypeError:
                poses = ()
            if len(poses) < 2 or any(not isinstance(pose, Pose) for pose in poses):
                differences.append('invalid_trajectory')
            elif any(left.t >= right.t for left, right in zip(poses, poses[1:])):
                differences.append('invalid_trajectory')
            elif not isclose(poses[-1].t - poses[0].t, protocol.horizon,
                             rel_tol=0.0, abs_tol=tolerance):
                differences.append('trajectory_horizon_mismatch')
            else:
                trajectory = poses
                if evaluator is None:
                    differences.append('shared_evaluator_unavailable')
                else:
                    shared_scores = dict(evaluator.evaluate(trajectory))
                    if any(not isfinite(value) for value in shared_scores.values()):
                        shared_scores = None
                        differences.append('invalid_shared_metrics')

    return ComparableOutput(spec, protocol, panel, native,
                            None if evaluator is None else evaluator.controller,
                            shared_scores, trajectory, tuple(differences))
