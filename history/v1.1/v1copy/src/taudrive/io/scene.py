"""M01: Causal camera alignment and planar coordinate transforms.

Camera poses map camera coordinates to ego coordinates. Ego poses map
forward-left ego coordinates to world coordinates. Angles are radians.
A plain camera mapping is accepted for compatibility with the prototype.
Use FrameGraph to inject additional calibration and validation settings.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field
from math import cos, hypot, isfinite, sin
from typing import Callable, Optional

from .observations import ObservationBatch


@dataclass(frozen=True)
class FrameGraph:
    cameras: Mapping
    front: str = 'front'
    ego_yaw: float = 0.0
    tolerance: float = 1e-9
    run_id: str = 'synthetic'
    supports_mask: bool = True
    image_reader: Optional[Callable] = None
    audit: Optional[list] = None


@dataclass(frozen=True)
class SceneEnvelope:
    frame_id: str
    t0: int
    cameras: dict
    mask: dict
    ego_xy: tuple
    calibration: dict = field(default_factory=dict)
    history: tuple = ()
    camera_history: dict = field(default_factory=dict)
    matrices: dict = field(default_factory=dict)
    view_a: dict = field(default_factory=dict)
    view_b: Optional[tuple] = None
    available: dict = field(default_factory=dict)
    validation: dict = field(default_factory=dict)
    provenance: tuple = ()


def _numbers(values, size):
    if not isinstance(values, (tuple, list)) or len(values) != size:
        raise ValueError('invalid coordinate dimensions')
    if not all(type(v) in (int, float) and isfinite(v) for v in values):
        raise ValueError('non-finite coordinate')
    return tuple(values)


def transform(point, pose, inverse=False):
    """Apply an SE(2) pose, or its inverse, to a planar point."""
    x, y = _numbers(point, 2)
    dx, dy, yaw = _numbers(pose, 3)
    c, s = cos(yaw), sin(yaw)
    if inverse:
        x, y = x - dx, y - dy
        return c * x + s * y, -s * x + c * y
    return dx + c * x - s * y, dy + s * x + c * y


def matrix(pose, inverse=False):
    """Return a directed homogeneous transform for column vectors."""
    dx, dy, yaw = _numbers(pose, 3)
    if inverse:
        dx, dy = transform((0, 0), pose, inverse=True)
        yaw = -yaw
    c, s = cos(yaw), sin(yaw)
    return ((c, -s, dx), (s, c, dy), (0.0, 0.0, 1.0))


def interpolate(history, timestamp):
    """Interpolate sorted causal samples strictly within their support."""
    if type(timestamp) is not int or not history:
        raise ValueError('invalid interpolation request')
    if not history[0][0] <= timestamp <= history[-1][0]:
        raise ValueError('outside history coverage')
    previous = history[0]
    for t, xy in history:
        if t == timestamp:
            return xy
        if t > timestamp:
            start, origin = previous
            weight = (timestamp - start) / (t - start)
            return tuple(a + weight * (b - a) for a, b in zip(origin, xy))
        previous = (t, xy)
    raise ValueError('outside history coverage')


def _image_view(image, config):
    """Crop and nearest-neighbor resize an injected HWC image to RGB."""
    height = len(image)
    width = len(image[0]) if height else 0
    if not width or any(len(row) != width for row in image):
        raise ValueError('invalid image shape')
    order = config.get('order', 'RGB')
    if order not in ('RGB', 'BGR'):
        raise ValueError('invalid channel order')
    crop = config.get('crop', (0, 0, width, height))
    left, top, w, h = _numbers(crop, 4)
    out_w, out_h = _numbers(config.get('size', (w, h)), 2)
    if any(type(v) is not int for v in (left, top, w, h, out_w, out_h)):
        raise ValueError('integer pixel dimensions required')
    if min(left, top) < 0 or min(w, h, out_w, out_h) <= 0:
        raise ValueError('invalid crop or size')
    if left + w > width or top + h > height:
        raise ValueError('crop outside image')
    def pixel(x, y):
        rgb = _numbers(image[top + y * h // out_h][left + x * w // out_w], 3)
        return rgb if order == 'RGB' else rgb[::-1]
    tensor = tuple(tuple(pixel(x, y) for x in range(out_w)) for y in range(out_h))
    intrinsics = None
    if 'intrinsics' in config:
        fx, fy, cx, cy = _numbers(config['intrinsics'], 4)
        if fx <= 0 or fy <= 0:
            raise ValueError('invalid focal length')
        sx, sy = out_w / w, out_h / h
        intrinsics = (fx * sx, fy * sy, (cx - left) * sx, (cy - top) * sy)
    return tensor, intrinsics


def _difference(a, b):
    if len(a) != len(b) or any(len(x) != len(y) for x, y in zip(a, b)):
        return None
    return max(abs(u - v) for row_a, row_b in zip(a, b)
               for p, q in zip(row_a, row_b) for u, v in zip(p, q))


def align(batch: ObservationBatch, t0: int, frame_graph) -> SceneEnvelope:
    """Choose the latest eligible sample per camera, breaking ties by seq.

    M00 supplies world XY positions without yaw. The injected ego_yaw is
    the decision heading. The latest causal position is held at t0 when
    there is no exact sample. Interpolation never uses a future position.
    Camera configs require max_age_ns and optionally supply pose,
    calibration_version, order, crop, size, intrinsics and view overrides
    under 'A' and 'B'. Image readers receive a reference and return HWC.
    """
    if type(t0) is not int or not 0 <= t0 <= batch.cutoff_ns:
        raise ValueError('invalid decision time')
    graph = frame_graph if isinstance(frame_graph, FrameGraph) else FrameGraph(frame_graph)
    if not isinstance(graph.cameras, Mapping):
        raise ValueError('invalid frame graph')
    tolerance, yaw = _numbers((graph.tolerance, graph.ego_yaw), 2)
    if tolerance < 0 or not isinstance(graph.run_id, str) or not graph.run_id:
        raise ValueError('invalid validation settings')
    positions = {}
    for t, xy in batch.ego_history:
        if t <= t0:
            point = _numbers(xy, 2)
            if t in positions and positions[t] != point:
                raise ValueError('ambiguous ego history')
            positions[t] = point
    if not positions:
        raise ValueError('no causal ego history')
    world_history = tuple(sorted(positions.items()))
    ego_xy = world_history[-1][1]
    ego_pose = (*ego_xy, yaw)
    history = tuple((t, transform(xy, ego_pose, inverse=True))
                    for t, xy in world_history)
    matrices = {'ego_to_world': matrix(ego_pose),
                'world_to_ego': matrix(ego_pose, inverse=True)}
    candidates = {}
    calibration = {}
    poses = [ego_pose]
    for camera, config in graph.cameras.items():
        if not isinstance(camera, str) or not camera or not isinstance(config, Mapping):
            raise ValueError('invalid camera configuration')
        age = config.get('max_age_ns')
        if type(age) is not int or age < 0:
            raise ValueError('invalid max_age_ns')
        pose = _numbers(config.get('pose', (0, 0, 0)), 3)
        version = config.get('calibration_version', batch.provenance[4])
        if not isinstance(version, str) or not version:
            raise ValueError('invalid calibration version')
        calibration[camera] = version
        candidates[camera] = []
        matrices[(camera, 'ego')] = matrix(pose)
        matrices[('ego', camera)] = matrix(pose, inverse=True)
        poses.append(pose)
    for camera, t, seq, ref in batch.frames:
        if camera in candidates and 0 <= t0 - t <= graph.cameras[camera]['max_age_ns']:
            candidates[camera].append((t, seq, ref))
    camera_history = {
        camera: tuple(sorted(rows, key=lambda r: (r[0], -1 if r[1] is None else r[1])))
        for camera, rows in candidates.items()
    }
    chosen = {camera: rows[-1] for camera, rows in camera_history.items() if rows}
    mask = {camera: camera in chosen for camera in graph.cameras}
    available = {'A': bool(chosen) and (graph.supports_mask or all(mask.values())),
                 'B': graph.front in chosen}
    view_a = {camera: tuple(row[2] for row in rows)
              for camera, rows in camera_history.items()}
    view_b = chosen.get(graph.front)
    error = 0.0
    for pose in poses:
        for point in ((0.0, 0.0), (1.0, 0.0), (0.0, -1.0), (0.0, 1.0)):
            recovered = transform(transform(point, pose), pose, inverse=True)
            distance = hypot(recovered[0] - point[0], recovered[1] - point[1])
            if not isfinite(distance) or distance > tolerance:
                raise ValueError('round-trip tolerance exceeded')
            error = max(error, distance)
    validation = {
        'run_id': graph.run_id, 'frame_id': batch.frame_id, 't0': t0,
        'split': batch.provenance[2], 'source_sha': batch.provenance[3],
        'transform_sha': batch.provenance[4], 'tolerance': tolerance,
        'round_trip_error': error, 'active_sensors': tuple(sorted(chosen)),
        'matrices': matrices, 'calibration': calibration,
        'tensor_difference': None, 'intrinsics': {}, 'intrinsics_difference': None,
        'capture_ego_xy': {
            camera: interpolate(history, row[0])
            if history[0][0] <= row[0] <= history[-1][0] else None
            for camera, row in chosen.items()
        },
    }
    if graph.image_reader is not None and view_b is not None:
        config = graph.cameras[graph.front]
        image = graph.image_reader(view_b[2])
        a, ka = _image_view(image, {**config, **config.get('A', {})})
        b, kb = _image_view(image, {**config, **config.get('B', {})})
        validation['tensor_difference'] = _difference(a, b)
        validation['intrinsics'] = {'A': ka, 'B': kb}
        if ka is not None and kb is not None:
            validation['intrinsics_difference'] = max(abs(x - y) for x, y in zip(ka, kb))
    result = SceneEnvelope(batch.frame_id, t0, chosen, mask, ego_xy,
                           calibration, history, camera_history, matrices,
                           view_a, view_b, available, validation, batch.provenance)
    if graph.audit is not None:
        graph.audit.append(validation)
    return result
