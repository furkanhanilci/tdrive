"""M07: Dependency-injected flow planning with native trajectory retention.

The injected adapter owns model loading, device handling and noise generation.
Its run method accepts the keyword arguments used below and returns a mapping
with trajectories shaped [samples][50][x, y, heading] and times_s shaped [50].
The adapter must bind each sample to its corresponding seed. Coordinate and
heading conventions are supplied explicitly by the adapter configuration.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field
from math import hypot, isfinite
from typing import Any, Callable, Optional


SOURCE_VERSION = '28091c1532e869bc7aee91fc0aef6b3e6fd0b2e0'
MODES = {'planner-rl': 'REASONING_PLANNING', 'planner-sft': 'PLANNING'}


def _number(value):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError('expected a finite number')
    return value


def _sequence(value, length, name):
    if not isinstance(value, (tuple, list)) or len(value) != length:
        raise ValueError(f'invalid {name} length, expected {length}')
    return value


@dataclass(frozen=True)
class Settings:
    run_id: str
    split: str
    axes: tuple
    heading_convention: str
    weights: str = 'planner-rl'
    source_version: str = SOURCE_VERSION
    position_tolerance: float = 1e-6
    heading_tolerance: float = 1e-6
    time_tolerance: float = 1e-9

    def __post_init__(self):
        if self.weights not in MODES:
            raise ValueError('unsupported planner weights')
        for value in (self.run_id, self.split, self.source_version,
                      self.heading_convention):
            if not isinstance(value, str) or not value.strip():
                raise ValueError('missing provenance or heading convention')
        _sequence(self.axes, 2, 'axes')
        if any(not isinstance(a, str) or not a.strip() for a in self.axes):
            raise ValueError('invalid axis convention')
        object.__setattr__(self, 'axes', tuple(self.axes))
        for value in (self.position_tolerance, self.heading_tolerance,
                      self.time_tolerance):
            if _number(value) < 0:
                raise ValueError('negative tolerance')


class PlannerPool:
    """Reuse one adapter per checkpoint for the lifetime of this pool."""

    def __init__(self, loader: Callable):
        self._loader = loader
        self._models = {}

    def get(self, weights, source_version):
        key = (weights, source_version)
        if key not in self._models:
            model = self._loader(weights, source_version)
            if not callable(getattr(model, 'run', None)):
                raise TypeError('planner must expose run')
            self._models[key] = model
        return self._models[key]


@dataclass(frozen=True)
class FlowScene:
    scene: Any
    route: Any
    planners: PlannerPool
    settings: Settings
    m03_task: Any = None
    sampling: Mapping = field(default_factory=dict)


@dataclass(frozen=True)
class NativeTrajectory:
    seed: int
    poses: tuple
    times_s: tuple


@dataclass(frozen=True)
class NativeTrajectorySet:
    frame_id: str
    t0: int
    trajectories: tuple
    seeds: tuple
    settings: Settings
    mode: str
    sampling: dict
    planning_reasoning: Any
    m03_task: Any
    shared_reasoning: bool
    duplicate_pairs: tuple
    compute_id: Optional[str]
    compute_cost: float


@dataclass(frozen=True)
class Deviation:
    max_position: float
    max_heading: float
    max_time: float
    within_tolerance: bool


def _trajectory(poses, times_s, seed, tolerance):
    raw = _sequence(poses, 50, 'native poses')
    poses = tuple(tuple(_number(v) for v in _sequence(p, 3, 'pose'))
                  for p in raw)
    times = tuple(_number(t) for t in _sequence(times_s, 50, 'source times'))
    if times[0] <= 0 or any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError('source times must be positive and increasing')
    if abs(times[-1] - 5.0) > tolerance:
        raise ValueError('native horizon must end at five seconds')
    return NativeTrajectory(seed, poses, times)


def generate_flow(scene_a, k, seed):
    """Generate k candidates in one adapter call using consecutive seeds."""
    if type(k) is not int or k <= 0:
        raise ValueError('k must be a positive integer')
    if type(seed) is not int or seed < 0:
        raise ValueError('seed must be a nonnegative integer')
    if not isinstance(scene_a, FlowScene):
        raise TypeError('expected FlowScene')
    scene = scene_a.scene
    cfg = scene_a.settings
    if not isinstance(scene.view_a, Mapping) or not scene.view_a:
        raise ValueError('missing A view')
    if scene_a.route is None:
        raise ValueError('missing route')
    ego = tuple(_number(v) for v in _sequence(scene.ego_xy, 2, 'ego'))
    seeds = tuple(range(seed, seed + k))
    mode = MODES[cfg.weights]
    sampling = dict(scene_a.sampling)
    model = scene_a.planners.get(cfg.weights, cfg.source_version)
    result = model.run(view_a=scene.view_a, ego_xy=ego,
                       ego_history=scene.history, route=scene_a.route,
                       mode=mode, num_samples=k, seeds=seeds,
                       sampling=dict(sampling))
    if not isinstance(result, Mapping):
        raise ValueError('invalid planner result')
    batch = _sequence(result.get('trajectories'), k, 'trajectory batch')
    if 'seeds' in result and tuple(result['seeds']) != seeds:
        raise ValueError('planner returned different seeds')
    candidates = tuple(_trajectory(raw, result.get('times_s'), s,
                                   cfg.time_tolerance)
                       for raw, s in zip(batch, seeds))
    duplicates = tuple((i, j) for i in range(k) for j in range(i + 1, k)
                       if candidates[i].poses == candidates[j].poses)
    reasoning = result.get('reasoning')
    shared = result.get('shared_reasoning', reasoning is not None and k > 1)
    if type(shared) is not bool:
        raise ValueError('invalid reasoning sharing flag')
    cost = _number(result.get('compute_cost', 0.0))
    compute_id = result.get('compute_id')
    if cost < 0 or (compute_id is not None and
                    (not isinstance(compute_id, str) or not compute_id.strip())):
        raise ValueError('invalid compute accounting')
    return NativeTrajectorySet(scene.frame_id, scene.t0, candidates, seeds,
                               cfg, mode, sampling, reasoning, scene_a.m03_task,
                               shared, duplicates, compute_id, cost)


def compare_reference(generated, reference_poses, reference_times_s):
    """Measure raw-coordinate deviations against a supplied single example."""
    if len(generated.trajectories) != 1:
        raise ValueError('reference comparison requires one candidate')
    cfg = generated.settings
    actual = generated.trajectories[0]
    reference = _trajectory(reference_poses, reference_times_s, actual.seed,
                            cfg.time_tolerance)
    position = max(hypot(a[0] - b[0], a[1] - b[1])
                   for a, b in zip(actual.poses, reference.poses))
    heading = max(abs(a[2] - b[2])
                  for a, b in zip(actual.poses, reference.poses))
    time = max(abs(a - b) for a, b in zip(actual.times_s, reference.times_s))
    return Deviation(position, heading, time,
                     position <= cfg.position_tolerance and
                     heading <= cfg.heading_tolerance and
                     time <= cfg.time_tolerance)


def compare_sampling(scene_a, k, seed):
    """Return batched and individual outputs with per-seed deviations."""
    batch = generate_flow(scene_a, k, seed)
    singles = tuple(generate_flow(scene_a, 1, s) for s in batch.seeds)
    deviations = tuple(compare_reference(single, candidate.poses,
                                         candidate.times_s)
                       for single, candidate in zip(singles, batch.trajectories))
    return batch, singles, deviations


def compare_modes(scene_a, k, seed):
    """Run both checkpoint configurations with identical scene and seeds."""
    from dataclasses import replace
    return {weights: generate_flow(
                replace(scene_a, settings=replace(scene_a.settings, weights=weights)),
                k, seed)
            for weights in MODES}


def total_compute(records):
    """Count shared operations once using adapter-provided compute IDs.

    Records may include M03 operations exposing compute_id and compute_cost.
    Unidentified operations are counted independently.
    """
    seen = {}
    total = 0.0
    for record in records:
        key = record.compute_id
        cost = _number(record.compute_cost)
        if cost < 0:
            raise ValueError('negative compute cost')
        if key is not None:
            if key in seen:
                if seen[key] != cost:
                    raise ValueError('inconsistent shared compute cost')
                continue
            seen[key] = cost
        total += cost
    return total
