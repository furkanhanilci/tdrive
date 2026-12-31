"""M08: injected diffusion planner and recorded/live parity diagnostics.

The backend supplies build_backbone(), condition(embedding, ego, route)
and get_action(conditioning, noise). All tensors are nested numeric sequences.
No model weights, cached features or filesystem access are required here.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from math import isfinite


STAGES = ('image', 'embedding', 'conditioning', 'denoising')
TIMES = tuple(i / 2 for i in range(1, 9))


def _tensor(value):
    if type(value) in (int, float):
        if not isfinite(value):
            raise ValueError('non-finite tensor value')
        return float(value)
    if not isinstance(value, (tuple, list)) or not value:
        raise ValueError('expected a nonempty numeric tensor')
    result = tuple(_tensor(item) for item in value)
    if any(_shape(item) != _shape(result[0]) for item in result[1:]):
        raise ValueError('ragged tensor')
    return result


def _shape(value):
    return (len(value),) + _shape(value[0]) if isinstance(value, tuple) else ()


def _flat(value):
    if isinstance(value, tuple):
        for item in value:
            yield from _flat(item)
    else:
        yield value


def image_tensor(image, order='RGB'):
    """Convert an HWC byte-range image into normalized RGB CHW floats."""
    pixels = _tensor(image)
    shape = _shape(pixels)
    if len(shape) != 3 or shape[-1] != 3 or order not in ('RGB', 'BGR'):
        raise ValueError('expected an RGB or BGR HWC image')
    if any(not 0 <= value <= 255 for value in _flat(pixels)):
        raise ValueError('pixel outside byte range')
    channels = (0, 1, 2) if order == 'RGB' else (2, 1, 0)
    return tuple(tuple(tuple(pixel[c] / 255.0 for pixel in row)
                       for row in pixels) for c in channels)


@dataclass(frozen=True)
class RunConfig:
    run_id: str
    split: str
    source_version: str
    atol: float = 1e-8
    rtol: float = 1e-6

    def __post_init__(self):
        if not all(isinstance(v, str) and v.strip() for v in
                   (self.run_id, self.split, self.source_version)):
            raise ValueError('missing run provenance')
        for value in (self.atol, self.rtol):
            if type(value) not in (int, float) or not isfinite(value) or value < 0:
                raise ValueError('invalid tolerance')


@dataclass(frozen=True)
class FeatureInfo:
    name: str
    shape: tuple
    dtype: str
    sample_id: str


@dataclass(frozen=True)
class ParityRecord:
    config: RunConfig
    sample_id: str
    recorded_features: tuple
    memory_features: tuple
    max_abs_error: dict
    first_divergence: object
    noise: tuple

    @property
    def passed(self):
        return self.first_divergence is None


@dataclass(frozen=True)
class NativeTrajectorySet:
    sample_id: str
    pred_traj: tuple
    features: tuple
    config: RunConfig
    parity: object = None
    times_s: tuple = TIMES
    frame: str = 'ego_forward_left'

    @property
    def k(self):
        return len(self.pred_traj)


@dataclass(frozen=True)
class SceneB:
    sample_id: str
    image: tuple
    ego: tuple
    route: str
    adapter: object = field(repr=False, compare=False)
    source: str = 'memory'
    _proof: object = field(default=None, repr=False, compare=False)


@dataclass(frozen=True)
class _Proof:
    observation: tuple
    adapter: object
    record: ParityRecord


def _observation(scene):
    return scene.sample_id, scene.image, scene.ego, scene.route, scene.source


def _metadata(trace, sample_id):
    return tuple(FeatureInfo(name, _shape(value), 'float64', sample_id)
                 for name, value in trace.items())


def _noise_batch(noise, k):
    if type(k) is not int or k < 1:
        raise ValueError('k must be a positive integer')
    if not isinstance(noise, (list, tuple)) or len(noise) != k:
        raise ValueError('supply one latent per candidate')
    batch = _tensor(noise)
    if len(_shape(batch)) < 2 or len(set(batch)) != k:
        raise ValueError('latents must be distinct nonempty tensors')
    return batch


def _compare(reference, actual, config):
    if _shape(reference) != _shape(actual):
        return float('inf'), False
    maximum = 0.0
    passed = True
    for a, b in zip(_flat(reference), _flat(actual)):
        delta = abs(a - b)
        maximum = max(maximum, delta)
        if delta > config.atol + config.rtol * abs(a):
            passed = False
    return maximum, passed


class DiffusionAdapter:
    """Use an injected reader for recordings and a live visual backbone for both paths."""

    def __init__(self, backend, config, reader=None, audit=None):
        if not isinstance(config, RunConfig):
            raise ValueError('RunConfig required')
        self.backend = backend
        self.config = config
        self.reader = reader
        self.audit = [] if audit is None else audit
        self.backbone = backend.build_backbone()
        if not callable(self.backbone):
            raise ValueError('cache disabled: a callable visual backbone is required')

    def memory(self, sample_id, image, ego, route, order='RGB'):
        if not isinstance(sample_id, str) or not sample_id.strip():
            raise ValueError('missing sample id')
        if not isinstance(route, str) or not route.strip():
            raise ValueError('missing route command')
        state = _tensor(ego)
        if len(_shape(state)) != 1 or len(state) < 2:
            raise ValueError('expected an ego state vector')
        return SceneB(sample_id, image_tensor(image, order), state, route, self)

    def recorded(self, sample_id, reference, ego, route, order='RGB'):
        if not callable(self.reader):
            raise ValueError('recorded image reader required')
        scene = self.memory(sample_id, self.reader(reference), ego, route, order)
        return replace(scene, source='recorded')

    def aligned(self, envelope, route):
        """Consume M01's already aligned RGB front view and ego position."""
        if envelope.view_b is None or not envelope.available.get('B', True):
            raise ValueError('B view unavailable')
        return self.memory(envelope.frame_id, envelope.view_b, envelope.ego_xy, route)

    def carla(self, sample_id, front_bgra, ego, route):
        """Accept unpacked CARLA BGRA rows, without using simulator APIs."""
        pixels = _tensor(front_bgra)
        shape = _shape(pixels)
        if len(shape) != 3 or shape[-1] != 4:
            raise ValueError('expected HWC BGRA camera input')
        bgr = tuple(tuple(pixel[:3] for pixel in row) for row in pixels)
        return self.memory(sample_id, bgr, ego, route, 'BGR')

    def features(self, scene):
        if not isinstance(scene, SceneB) or scene.adapter is not self:
            raise ValueError('scene belongs to another adapter')
        embedding = _tensor(self.backbone(scene.image))
        conditioning = _tensor(self.backend.condition(embedding, scene.ego, scene.route))
        return {'image': scene.image, 'embedding': embedding,
                'conditioning': conditioning}

    def _action(self, conditioning, latent):
        output = self.backend.get_action(conditioning, latent)
        if not isinstance(output, Mapping) or 'pred_traj' not in output:
            raise ValueError('backend must return pred_traj')
        trajectory = _tensor(output['pred_traj'])
        if _shape(trajectory) != (8, 3):
            raise ValueError('expected eight (x, y, yaw) poses at 0.5 s intervals')
        return trajectory

    def _trace(self, scene, latent):
        trace = self.features(scene)
        trace['denoising'] = self._action(trace['conditioning'], latent)
        return trace

    def verify(self, recorded, memory, noise):
        """Run K=1 with a shared latent. Return the live scene and parity record."""
        if recorded.source != 'recorded' or memory.source != 'memory':
            raise ValueError('expected recorded and memory scenes')
        if (recorded.sample_id, recorded.ego, recorded.route) != (
                memory.sample_id, memory.ego, memory.route):
            raise ValueError('sample, ego and route must match')
        latent = _noise_batch((noise,), 1)[0]
        reference = self._trace(recorded, latent)
        actual = self._trace(memory, latent)
        errors = {}
        first = None
        for stage in STAGES:
            errors[stage], passed = _compare(reference[stage], actual[stage], self.config)
            if not passed and first is None:
                first = stage
        record = ParityRecord(self.config, memory.sample_id,
                              _metadata(reference, recorded.sample_id),
                              _metadata(actual, memory.sample_id), errors, first, latent)
        self.audit.append(record)
        proof = _Proof(_observation(memory), self, record) if record.passed else None
        return replace(memory, _proof=proof), record


def generate_diffusion(scene_b, k, noise):
    """Generate K native trajectories using one shared context and K explicit latents."""
    if not isinstance(scene_b, SceneB):
        raise ValueError('SceneB required')
    latents = _noise_batch(noise, k)
    adapter = scene_b.adapter
    proof = scene_b._proof
    verified = (isinstance(proof, _Proof) and proof.adapter is adapter
                and proof.observation == _observation(scene_b)
                and proof.record.config == adapter.config and proof.record.passed)
    if k > 1 and not verified:
        raise ValueError('successful K=1 recorded/live parity required before sampling')
    trace = adapter.features(scene_b)
    trajectories = tuple(adapter._action(trace['conditioning'], latent)
                         for latent in latents)
    return NativeTrajectorySet(scene_b.sample_id, trajectories,
                               _metadata(trace, scene_b.sample_id), adapter.config,
                               proof.record if verified else None)
