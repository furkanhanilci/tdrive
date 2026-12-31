"""Pydantic v2 contract schemas for TAUDRIVE inter-module packets (03_Entegrasyon.md §1)."""
from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PacketHeader(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    schema_version: int = Field(default=1, ge=1)
    run_id: str = Field(min_length=1)
    episode_id: str = Field(min_length=1)
    observation_id: str = Field(min_length=1)
    generation: int = Field(ge=0)
    source_ns: int = Field(ge=0)
    parents: tuple[str, ...] = ()


class SceneEnvelopePacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    camera_id: tuple[str, ...]
    frame_ref: dict[str, str]
    capture_ns: dict[str, int]
    K: dict[str, tuple[float, float, float, float]] = Field(default_factory=dict)
    T_ego_camera: dict[str, tuple[float, float, float]] = Field(default_factory=dict)
    ego_history: tuple[tuple[int, tuple[float, float]], ...]
    route: tuple[tuple[float, float], ...]
    mask: dict[str, bool]


class ActorEvidencePacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    track_id: str
    actor_class: str = Field(alias="class")
    box: tuple[float, float, float, float, float]
    visibility: bool
    association_score: float = Field(ge=0.0, le=1.0)
    measured_ns: int = Field(ge=0)


class ForecastEvidencePacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    track_id: str
    mode_id: str
    probability: float = Field(ge=0.0, le=1.0)
    times: tuple[int, ...]
    xy: tuple[tuple[float, float], ...]
    uncertainty_kind: str = "uncalibrated_envelope"


class ClaimSetPacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    claim_id: str
    actor_ref: Optional[str] = None
    region: Optional[str] = None
    predicate: str
    polarity: Literal["affirmed", "negated", "not_visible"]
    horizon_s: float = Field(ge=0.0)
    source_span: tuple[int, int]


class GroundedClaimPacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    claim_id: str
    status: Literal["SUPPORTED", "CONTRADICTED", "UNKNOWN", "CONFLICT", "STALE"]
    support_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    evidence_refs: tuple[str, ...] = ()
    age_s: Optional[float] = Field(default=None, ge=0.0)
    is_forecast: bool = False


class NativeTrajectorySetPacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    generator: Literal["M07", "M08"]
    seed: tuple[int, ...]
    ids: tuple[str, ...]
    times: tuple[float, ...]
    frame: str = "ego_forward_left"
    xy_yaw: tuple[tuple[tuple[float, float, float], ...], ...]


class CandidateSetPacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    poses: tuple[tuple[tuple[float, float, float], ...], ...]
    mask: tuple[tuple[bool, ...], ...]
    source_ids: tuple[str, ...]
    native_dt: tuple[float, ...]
    t0: float = Field(ge=0.0)
    grid: tuple[float, ...]

    @field_validator("grid")
    @classmethod
    def _check_grid(cls, value: tuple[float, ...]) -> tuple[float, ...]:
        if len(value) != 40:
            raise ValueError("canonical grid must have 40 steps (0.1 s to 4.0 s)")
        return value


class PolicyProposalPacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    j: Optional[int] = None
    z: tuple[float, ...] = ()
    residual: tuple[float, ...] = ()
    logp: Optional[float] = None
    hidden_ref: str = ""
    behavior_version: str = Field(min_length=1)


class AcceptedReferencePacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    id: Optional[str] = None
    parent: Optional[str] = None
    poses: tuple[tuple[int, float, float, float], ...] = ()
    support_end: Optional[int] = None
    override_reason: Optional[str] = None


class ControlResultPacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    generation: int = Field(ge=0)
    reference: Optional[str] = None
    status: int
    u: Optional[tuple[float, float]] = None
    predicted_x: tuple[tuple[float, ...], ...] = ()
    slack: tuple[float, ...] = ()
    finish_ns: int = Field(ge=0)


class AuthorizationPacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    cycle: int = Field(ge=0)
    token: Optional[str] = None
    source: Literal["primary", "alternative", "none"]
    expires_ns: int = Field(ge=0)
    decision: str


class AppliedCommandPacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    header: PacketHeader
    token: Optional[str] = None
    cycle: Optional[int] = None
    requested: Optional[tuple[float, float, float]] = None
    sent: Optional[tuple[float, float, float]] = None
    acknowledgement: str


class RunManifest(BaseModel):
    model_config = ConfigDict(frozen=True)

    schema_version: int = 1
    run_id: str
    utc: str
    profile: Literal["P0", "P1", "P2", "P3"]
    split: str
    seed: int
    source_version: str
    solver_backend: str
    policy_mode: str
    config_hash: str
    environment: dict[str, Any] = Field(default_factory=dict)
    git_commits: dict[str, str] = Field(default_factory=dict)
