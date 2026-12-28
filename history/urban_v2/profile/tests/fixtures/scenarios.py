"""Canonical integration fixtures per 03_Entegrasyon.md §4:
1. straight (düz yol)
2. curve (viraj)
3. occluded_crosswalk (örtülü geçit)
4. irrelevant_traffic_light (ilgisiz trafik lambası)
"""
from __future__ import annotations

from dataclasses import dataclass
from math import cos, sin
from typing import Any


NS = 1_000_000_000


@dataclass(frozen=True)
class ScenarioFixture:
    name: str
    description: str
    frame_id: str
    t0_ns: int
    ego_xy: tuple[float, float]
    ego_yaw: float
    ego_speed: float
    ego_history: tuple[tuple[int, tuple[float, float]], ...]
    route: tuple[tuple[float, float], ...]
    route_command: str
    route_curvature: float
    front_image_rgb: tuple
    tracks: tuple[dict[str, Any], ...]
    motion: tuple[dict[str, Any], ...]
    signals: tuple[dict[str, Any], ...]
    teacher_claim_json: str
    expected_grounding_status: str
    road_half_width: float = 4.0


def _synthetic_image(seed_val: int) -> tuple:
    """Small deterministic 4x4 RGB HWC image sensitive to scene identity."""
    return tuple(
        tuple(
            (
                (seed_val * 37 + r * 29 + c * 17) % 256,
                (seed_val * 53 + r * 19 + c * 31) % 256,
                (seed_val * 71 + r * 11 + c * 23) % 256,
            )
            for c in range(4)
        )
        for r in range(4)
    )


def _linear_motion(t0_ns: int, x0: float, y0: float, vx: float, vy: float, horizon_s: float = 4.5) -> tuple:
    steps = int(horizon_s / 0.5)
    return tuple(
        (t0_ns + int(i * 0.5 * NS), x0 + vx * (i * 0.5), y0 + vy * (i * 0.5))
        for i in range(steps + 1)
    )


def build_fixtures() -> dict[str, ScenarioFixture]:
    t0 = 12 * NS

    # 1. Straight road (clear forward lane, distant lead vehicle moving at matching speed)
    straight = ScenarioFixture(
        name="straight",
        description="Duz yol: acik serit, 28 m onde ayni hizda giden arac.",
        frame_id="fixture_straight_001",
        t0_ns=t0,
        ego_xy=(0.0, 0.0),
        ego_yaw=0.0,
        ego_speed=6.0,
        ego_history=((t0 - 200_000_000, (-1.2, 0.0)), (t0 - 100_000_000, (-0.6, 0.0)), (t0, (0.0, 0.0))),
        route=((0.0, 0.0), (15.0, 0.0), (30.0, 0.0), (45.0, 0.0)),
        route_command="straight",
        route_curvature=0.0,
        front_image_rgb=_synthetic_image(1),
        tracks=(
            {
                "track_id": "veh_lead",
                "identity": "inst_lead_1",
                "visible": True,
                "class": "vehicle",
                "score": 0.96,
                "position": (28.0, 0.0),
                "velocity": (6.0, 0.0),
                "measured_ns": t0 - 50_000_000,
                "uncertainty": {"std_m": 0.15},
            },
        ),
        motion=(
            {
                "track_id": "veh_lead",
                "identity": "inst_lead_1",
                "forecast_start_ns": t0,
                "support_ns": int(4.5 * NS),
                "modes": (
                    {
                        "mode_id": "m0",
                        "weight": 1.0,
                        "samples": _linear_motion(t0, 28.0, 0.0, 6.0, 0.0, 4.5),
                    },
                ),
            },
        ),
        signals=(),
        teacher_claim_json='{"actor":"on serit","relation":"acik","time":"+0 s","uncertainty":"low"}',
        expected_grounding_status="SUPPORTED",
        road_half_width=4.5,
    )

    # 2. Gentle left curve (viraj)
    curve_route = tuple(
        (25.0 * sin(theta), 25.0 * (1.0 - cos(theta)))
        for theta in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2)
    )
    curve = ScenarioFixture(
        name="curve",
        description="Viraj: sola kivrilan sabit yaricapli yol (R=25 m).",
        frame_id="fixture_curve_002",
        t0_ns=t0,
        ego_xy=(0.0, 0.0),
        ego_yaw=0.0,
        ego_speed=5.5,
        ego_history=((t0 - 200_000_000, (-1.1, 0.0)), (t0 - 100_000_000, (-0.55, 0.0)), (t0, (0.0, 0.0))),
        route=curve_route,
        route_command="left",
        route_curvature=0.03,
        front_image_rgb=_synthetic_image(2),
        tracks=(
            {
                "track_id": "veh_outer",
                "identity": "inst_outer_2",
                "visible": True,
                "class": "vehicle",
                "score": 0.92,
                "position": (18.0, -4.2),
                "velocity": (5.0, 0.5),
                "measured_ns": t0 - 40_000_000,
                "uncertainty": {"std_m": 0.2},
            },
        ),
        motion=(
            {
                "track_id": "veh_outer",
                "identity": "inst_outer_2",
                "forecast_start_ns": t0,
                "support_ns": int(4.5 * NS),
                "modes": (
                    {
                        "mode_id": "m0",
                        "weight": 1.0,
                        "samples": _linear_motion(t0, 18.0, -4.2, 5.0, 0.5, 4.5),
                    },
                ),
            },
        ),
        signals=(),
        teacher_claim_json='{"actor":"on serit","relation":"acik","time":"+0 s","uncertainty":"low"}',
        expected_grounding_status="SUPPORTED",
        road_half_width=5.5,
    )

    # 3. Occluded crosswalk (örtülü geçit): teacher claims crosswalk clear, but pedestrian region is occluded -> UNKNOWN!
    occluded = ScenarioFixture(
        name="occluded_crosswalk",
        description="Ortulu gecit: park etmis kamyon arkasindaki yaya gecidi gorunmuyor (M06 -> UNKNOWN).",
        frame_id="fixture_occluded_003",
        t0_ns=t0,
        ego_xy=(0.0, 0.0),
        ego_yaw=0.0,
        ego_speed=5.0,
        ego_history=((t0 - 200_000_000, (-1.0, 0.0)), (t0 - 100_000_000, (-0.5, 0.0)), (t0, (0.0, 0.0))),
        route=((0.0, 0.0), (15.0, 0.0), (30.0, 0.0), (45.0, 0.0)),
        route_command="straight",
        route_curvature=0.0,
        front_image_rgb=_synthetic_image(3),
        tracks=(
            {
                "track_id": "truck_occ",
                "identity": "inst_truck_3",
                "visible": True,
                "class": "truck",
                "score": 0.98,
                "position": (14.0, -3.4),
                "velocity": (0.0, 0.0),
                "measured_ns": t0 - 30_000_000,
                "uncertainty": {"std_m": 0.1},
            },
            {
                "track_id": "ped_hidden",
                "identity": "inst_ped_3",
                "visible": False,
                "class": "pedestrian",
                "score": 0.45,
                "position": (16.5, -4.4),
                "velocity": (0.0, 0.1),
                "measured_ns": t0 - 30_000_000,
                "uncertainty": {"std_m": 0.6},
            },
        ),
        motion=(
            {
                "track_id": "truck_occ",
                "identity": "inst_truck_3",
                "forecast_start_ns": t0,
                "support_ns": int(4.5 * NS),
                "modes": (
                    {
                        "mode_id": "m0",
                        "weight": 1.0,
                        "samples": _linear_motion(t0, 14.0, -3.4, 0.0, 0.0, 4.5),
                    },
                ),
            },
            {
                "track_id": "ped_hidden",
                "identity": "inst_ped_3",
                "forecast_start_ns": t0,
                "support_ns": int(4.5 * NS),
                "modes": (
                    {
                        "mode_id": "m0",
                        "weight": 1.0,
                        "samples": _linear_motion(t0, 16.5, -4.4, 0.0, 0.1, 4.5),
                    },
                ),
            },
        ),
        signals=(),
        teacher_claim_json='{"actor":"yaya gecidi","relation":"bos","time":"+0 s","uncertainty":"medium"}',
        expected_grounding_status="UNKNOWN",
        road_half_width=4.5,
    )

    # 4. Irrelevant traffic light (ilgisiz trafik lambası): green light on adjacent turn lane, NOT ego lane
    irrelevant_light = ScenarioFixture(
        name="irrelevant_traffic_light",
        description="Ilgisiz trafik lambasi: yan donus seridine ait yesil isik ego seridine baglanmamali.",
        frame_id="fixture_signal_004",
        t0_ns=t0,
        ego_xy=(0.0, 0.0),
        ego_yaw=0.0,
        ego_speed=5.5,
        ego_history=((t0 - 200_000_000, (-1.1, 0.0)), (t0 - 100_000_000, (-0.55, 0.0)), (t0, (0.0, 0.0))),
        route=((0.0, 0.0), (15.0, 0.0), (30.0, 0.0), (45.0, 0.0)),
        route_command="straight",
        route_curvature=0.0,
        front_image_rgb=_synthetic_image(4),
        tracks=(
            {
                "track_id": "veh_adj",
                "identity": "inst_adj_4",
                "visible": True,
                "class": "vehicle",
                "score": 0.94,
                "position": (20.0, 3.8),
                "velocity": (4.0, 0.0),
                "measured_ns": t0 - 20_000_000,
                "uncertainty": {"std_m": 0.15},
            },
        ),
        motion=(
            {
                "track_id": "veh_adj",
                "identity": "inst_adj_4",
                "forecast_start_ns": t0,
                "support_ns": int(4.5 * NS),
                "modes": (
                    {
                        "mode_id": "m0",
                        "weight": 1.0,
                        "samples": _linear_motion(t0, 20.0, 3.8, 4.0, 0.0, 4.5),
                    },
                ),
            },
        ),
        signals=(
            {
                "region": {"id": "tl_left_turn", "lane_id": "lane_left_turn", "stop_line_id": "stop_left"},
                "crop": {"color": "green"},
            },
            {
                "region": {"id": "tl_ego_main", "lane_id": "lane_ego", "stop_line_id": "stop_ego"},
                "crop": {"color": "red"},
            },
        ),
        teacher_claim_json='{"actor":"ego isigi","relation":"yesil","time":"+0 s","uncertainty":"low"}',
        expected_grounding_status="CONTRADICTED",
        road_half_width=4.5,
    )

    return {
        "straight": straight,
        "curve": curve,
        "occluded_crosswalk": occluded,
        "irrelevant_traffic_light": irrelevant_light,
    }
