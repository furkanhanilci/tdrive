"""Coordinate frame conversions for TAUDRIVE (03_Entegrasyon.md §2).

Canonical ego frame:
- x: forward (m)
- y: left (m)
- yaw: counter-clockwise positive (rad)

CARLA local/world convention:
- x: forward (m)
- y: right (m)
- yaw: clockwise positive (deg)
"""
from __future__ import annotations

from dataclasses import dataclass
from math import atan2, cos, degrees, isfinite, pi, radians, sin
from typing import Iterable, Sequence

import numpy as np


@dataclass(frozen=True)
class EgoPose:
    x: float
    y: float
    yaw: float  # radians, CCW positive

    def as_tuple(self) -> tuple[float, float, float]:
        return (self.x, self.y, self.yaw)


@dataclass(frozen=True)
class CARLAPose:
    x: float
    y: float
    yaw_deg: float  # degrees, CW positive


def wrap_angle(angle_rad: float) -> float:
    """Wrap an angle in radians into (-pi, pi]."""
    if not isfinite(angle_rad):
        raise ValueError("non-finite angle")
    wrapped = float(atan2(sin(angle_rad), cos(angle_rad)))
    if wrapped <= -pi + 1e-12:
        return float(pi)
    return wrapped


def unwrap_angles(angles_rad: Sequence[float]) -> tuple[float, ...]:
    """Unwrap radians across the +/-pi boundary before interpolation."""
    if not angles_rad:
        return ()
    out = [wrap_angle(float(angles_rad[0]))]
    for raw in angles_rad[1:]:
        current = float(raw)
        delta = wrap_angle(current - out[-1])
        out.append(out[-1] + delta)
    return tuple(out)


def carla_to_ego_pose(pose: CARLAPose) -> EgoPose:
    """Convert CARLA right-y / clockwise-deg pose into canonical forward-left CCW rad."""
    return EgoPose(x=float(pose.x), y=-float(pose.y), yaw=wrap_angle(-radians(pose.yaw_deg)))


def ego_to_carla_pose(pose: EgoPose) -> CARLAPose:
    """Convert canonical forward-left CCW rad pose into CARLA right-y / CW deg."""
    return CARLAPose(x=float(pose.x), y=-float(pose.y), yaw_deg=float(-degrees(wrap_angle(pose.yaw))))


def se2_matrix(pose: EgoPose | Sequence[float]) -> np.ndarray:
    """Return 3x3 homogeneous SE(2) matrix T_A_B mapping points in B to A."""
    x, y, yaw = (pose.x, pose.y, pose.yaw) if isinstance(pose, EgoPose) else tuple(pose)
    c, s = cos(yaw), sin(yaw)
    return np.array([[c, -s, x], [s, c, y], [0.0, 0.0, 1.0]], dtype=np.float64)


def invert_se2(mat: np.ndarray) -> np.ndarray:
    """Exact inverse of an SE(2) homogeneous transform matrix."""
    rot = mat[:2, :2]
    trans = mat[:2, 2]
    inv = np.eye(3, dtype=np.float64)
    inv[:2, :2] = rot.T
    inv[:2, 2] = -(rot.T @ trans)
    return inv


def transform_point(mat: np.ndarray, point: Sequence[float]) -> tuple[float, float]:
    vec = np.array([float(point[0]), float(point[1]), 1.0], dtype=np.float64)
    res = mat @ vec
    return (float(res[0]), float(res[1]))


def reexpress_plan_poses(
    poses_old: Iterable[Sequence[float]],
    old_ego_world: EgoPose,
    new_ego_world: EgoPose,
) -> tuple[tuple[float, float, float], ...]:
    """Re-express an older plan into the current ego frame: inv(T_world_new) @ T_world_old @ p_old."""
    t_old = se2_matrix(old_ego_world)
    t_new_inv = invert_se2(se2_matrix(new_ego_world))
    rel = t_new_inv @ t_old
    dyaw = wrap_angle(old_ego_world.yaw - new_ego_world.yaw)
    out = []
    for x, y, yaw in poses_old:
        nx, ny = transform_point(rel, (x, y))
        out.append((nx, ny, wrap_angle(float(yaw) + dyaw)))
    return tuple(out)
