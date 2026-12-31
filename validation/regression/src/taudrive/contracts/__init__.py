"""TAUDRIVE data contracts, coordinate frames, and clock domain guards."""

from .clocks import ClockDomainError, SimClock, WallClock, measure_age_ns, timing_breakdown_s
from .frames import (
    CARLAPose,
    EgoPose,
    carla_to_ego_pose,
    ego_to_carla_pose,
    invert_se2,
    reexpress_plan_poses,
    se2_matrix,
    transform_point,
    unwrap_angles,
    wrap_angle,
)
from typing import TYPE_CHECKING

# NAVSIM and CARLA workers need environment paths without the schema runtime.
if TYPE_CHECKING:
    from .schema import (
        AcceptedReferencePacket,
        ActorEvidencePacket,
        AppliedCommandPacket,
        AuthorizationPacket,
        CandidateSetPacket,
        ClaimSetPacket,
        ControlResultPacket,
        ForecastEvidencePacket,
        GroundedClaimPacket,
        NativeTrajectorySetPacket,
        PacketHeader,
        PolicyProposalPacket,
        RunManifest,
        SceneEnvelopePacket,
    )


def __getattr__(name):
    if name in __all__:
        from . import schema
        value = getattr(schema, name)
        globals()[name] = value
        return value
    raise AttributeError(name)


__all__ = [
    "AcceptedReferencePacket",
    "ActorEvidencePacket",
    "AppliedCommandPacket",
    "AuthorizationPacket",
    "CARLAPose",
    "CandidateSetPacket",
    "ClaimSetPacket",
    "ClockDomainError",
    "ControlResultPacket",
    "EgoPose",
    "ForecastEvidencePacket",
    "GroundedClaimPacket",
    "NativeTrajectorySetPacket",
    "PacketHeader",
    "PolicyProposalPacket",
    "RunManifest",
    "SceneEnvelopePacket",
    "SimClock",
    "WallClock",
    "carla_to_ego_pose",
    "ego_to_carla_pose",
    "invert_se2",
    "measure_age_ns",
    "reexpress_plan_poses",
    "se2_matrix",
    "timing_breakdown_s",
    "transform_point",
    "unwrap_angles",
    "wrap_angle",
]
