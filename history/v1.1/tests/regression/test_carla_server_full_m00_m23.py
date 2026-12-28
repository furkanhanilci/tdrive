"""Integration tests verifying workers/taudrive_carla_server.py runs genuine M00-M23 end-to-end."""
from __future__ import annotations

from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from workers.taudrive_carla_server import FullArchitectureCarlaEngine


def _base_req(step: int = 1, mode: str = "C8_tauDRIVE_Full", actors=None, signals=None, faults=None):
    return {
        "op": "decide",
        "mode": mode,
        "sim_ns": step * 50_000_000,
        "deadline_ms": 50.0,
        "ego": {
            "x": float(step * 0.4),
            "y": 0.0,
            "yaw_rad": 0.0,
            "speed_mps": 7.5,
            "yaw_rate_rps": 0.0,
            "accel_mps2": 0.0,
        },
        "waypoints": [[float(step * 0.4 + 2.0 * i), 0.0, 8.0] for i in range(1, 16)],
        "actors": actors or [],
        "signals": signals or [],
        "faults": faults or {},
    }


def test_full_m00_m23_carla_engine_checkpoints_and_trace():
    eng = FullArchitectureCarlaEngine()
    assert eng.m05_loaded, "Real NAVSIM-trained M05 AutoE2E checkpoint must be loaded"
    assert eng.m11_loaded, "Real NAVSIM-trained M11 CVaR-PPO checkpoint must be loaded"

    eng.reset("test_ep_clean")
    for step in range(1, 9):
        resp = eng.decide(_base_req(step=step))
        assert resp["m00_accepted"] is True
        assert resp["m02_equivalent"] is True
        assert resp["m06_status"] == "SUPPORTED"
        assert resp["m09_actual_k"] == 6
        assert resp["m15_accepted"] is True
        assert resp["m22_source"] == "primary_acados"
        assert resp["m22_token"] is not None

    ts = eng.trace_summary()
    assert ts["m17_ok"] is True, f"M17 trace DAG errors: {ts['m17_errors']}"
    assert ts["m15_total_writes"] == 8
    assert ts["m15_rejected_writes"] == 0


def test_m00_leakage_rejection_live_server():
    eng = FullArchitectureCarlaEngine()
    eng.reset("test_ep_leak")
    with pytest.raises(Exception):
        eng.decide(_base_req(step=1, faults={"inject_future_frame": True}))


def test_m06_grounding_visible_occluded_stale_and_irrelevant_light():
    eng = FullArchitectureCarlaEngine()
    eng.reset("test_ep_m06")

    # 1. Visible lead vehicle -> CONTRADICTED
    r1 = eng.decide(_base_req(step=1, actors=[{"id": "lead_0", "kind": "vehicle", "x": 14.0, "y": 0.0, "vx": 0.0, "vy": 0.0, "visible": True, "age_ms": 20.0}]))
    assert r1["m06_status"] == "CONTRADICTED"

    # 2. Occluded pedestrian (visible=False) -> UNKNOWN (never SUPPORTED!)
    r2 = eng.decide(_base_req(step=2, actors=[{"id": "ped_0", "kind": "pedestrian", "x": 16.0, "y": -0.5, "vx": 0.0, "vy": 0.0, "visible": False, "age_ms": 20.0}]))
    assert r2["m06_status"] == "UNKNOWN"

    # 3. Stale sensor (> 500 ms age) -> STALE
    r3 = eng.decide(_base_req(step=25, actors=[{"id": "lead_1", "kind": "vehicle", "x": 20.0, "y": 0.0, "vx": 0.0, "vy": 0.0, "visible": True, "age_ms": 800.0}]))
    assert r3["m06_status"] == "STALE"

    # 4. C10 Irrelevant neighbor red traffic light + ego green -> SUPPORTED (no false braking!)
    r4 = eng.decide(_base_req(
        step=26,
        signals=[
            {"roi": "ego_tl", "color": "green", "lane_id": "lane_ego", "relevant": True},
            {"roi": "neighbor_tl", "color": "red", "lane_id": "lane_left", "relevant": False},
        ],
    ))
    assert r4["m06_status"] == "SUPPORTED"
    assert r4["brake"] == 0.0


def test_m22_guardian_rejects_late_solve_and_wrong_generation():
    eng = FullArchitectureCarlaEngine()
    eng.reset("test_ep_m22")

    # C21: Late solver (> 50 ms deadline) -> primary rejected, authorized alternative used
    r_late = eng.decide(_base_req(step=1, faults={"solver_delay_ms": 85.0}))
    assert r_late["m22_source"] == "m22_alternative"
    assert r_late["m22_reason"] == "late"
    assert r_late["m15_accepted"] is True

    # C22: Wrong generation -> primary rejected, authorized alternative used
    r_gen = eng.decide(_base_req(step=2, faults={"wrong_generation": True}))
    assert r_gen["m22_source"] == "m22_alternative"
    assert r_gen["m22_reason"] == "wrong_generation"
    assert r_gen["m15_accepted"] is True

    assert eng.trace_summary()["m17_ok"] is True
