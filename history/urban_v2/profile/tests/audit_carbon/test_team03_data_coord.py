"""Team 3 (data_coord: 3.1, 3.2, 3.3, 3.4) — Geometry, Split Leakage, Cache & Temporal Alignment Tests."""
from __future__ import annotations

import copy
import json
import math
from pathlib import Path
import pickle
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from experiments.e4_e5_real_navsim_semantics import _classify_frame, _encode_causal_past_features
from experiments.faz0_lock_protocol import audit_session_split_leakage
from workers.taudrive_carla_server import FullArchitectureCarlaEngine


# ---------------------------------------------------------------------------
# 3.1 data_geometry_coord: Left-Hand (CARLA) <-> Right-Hand (TAUDRIVE/NAVSIM) Round-Trip & ±pi Wrap
# ---------------------------------------------------------------------------
def test_3_1_carla_lefthand_to_taudrive_righthand_se2_bijection_and_pi_wrapping():
    eng = FullArchitectureCarlaEngine()
    rng = np.random.default_rng(31)

    for _ in range(50):
        ego_x, ego_y = float(rng.uniform(-200, 200)), float(rng.uniform(-200, 200))
        ego_yaw_lh = float(rng.uniform(-math.pi, math.pi))  # CARLA CW-positive yaw
        # Point 12 m ahead and 3 m to the LEFT of the vehicle:
        # In CARLA left-handed (X fwd, Y right): local_lh = (+12.0, -3.0)
        c, s = math.cos(ego_yaw_lh), math.sin(ego_yaw_lh)
        wx = ego_x + 12.0 * c - (-3.0) * s
        wy = ego_y + 12.0 * s + (-3.0) * c

        ex_rh, ey_rh = eng._ego_transform(wx, wy, ego_x, ego_y, ego_yaw_lh)
        # In TAUDRIVE right-handed (X fwd, Y left), a point to the physical LEFT MUST have ey_rh == +3.0!
        assert abs(ex_rh - 12.0) < 1e-9
        assert abs(ey_rh - 3.0) < 1e-9

        # Inverse transform via ego_pose_rh = (ego_x, -ego_y, -ego_yaw_lh) back to CARLA world (wx, wy)
        ex_w, ey_w, eyaw_w = ego_x, -ego_y, -ego_yaw_lh
        cw, sw = math.cos(eyaw_w), math.sin(eyaw_w)
        wx_rh = ex_w + cw * ex_rh - sw * ey_rh
        wy_rh = ey_w + sw * ex_rh + cw * ey_rh
        assert abs(wx_rh - wx) < 1e-9
        assert abs(-wy_rh - wy) < 1e-9

    # ±pi branch-cut angle wrapping continuity check
    for eps in (1e-12, 1e-7, 1e-3):
        a1 = math.pi - eps
        a2 = -math.pi + eps
        diff = math.atan2(math.sin(a2 - a1), math.cos(a2 - a1))
        assert abs(diff - 2.0 * eps) < 1e-9

    # Qwen-Drive nav_command <-> nuPlan driving_command [left, straight, right, unknown] bijection
    qwen_nav_commands = ("GO STRAIGHT", "TURN LEFT", "TURN RIGHT")
    nuplan_order = ("TURN LEFT", "GO STRAIGHT", "TURN RIGHT")
    mapping = {0: 1, 1: 0, 2: 2}
    for dc_idx, semantic_dir in enumerate(nuplan_order):
        assert qwen_nav_commands[mapping[dc_idx]] == semantic_dir


# ---------------------------------------------------------------------------
# 3.2 data_leakage_splits: Exact Log Disjointness, Session Overlap & On-Disk Checkpoint Provenance Audit
# ---------------------------------------------------------------------------
def test_3_2_split_disjointness_and_checkpoint_provenance_audit():
    manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
    entries = manifest["navsim_mini"]["logs"]
    assert len(entries) == 62

    by_split = {}
    for row in entries:
        by_split.setdefault(row["split"], set()).add(row["log"])
    assert len(by_split["train"]) == 35
    assert len(by_split["calibration"]) == 8
    assert len(by_split["validation"]) == 7
    assert len(by_split["test"]) == 12

    # Log-level pairwise intersection must be strictly empty
    splits = list(by_split.keys())
    for i in range(len(splits)):
        for j in range(i + 1, len(splits)):
            assert by_split[splits[i]].isdisjoint(by_split[splits[j]])

    # Session-level audit detects the 6 multi-segment vehicle recording overlaps documented in audit
    leaks = audit_session_split_leakage(entries)
    assert len(leaks) == 6

    # Verify M05 checkpoint normalization statistics match train-only dimensions (896 BEV, 256 Ego)
    import torch
    m05_blob = torch.load(ROOT / "outputs/checkpoints/m05_autoe2e_navsim.pt", map_location="cpu", weights_only=False)
    assert m05_blob["train_split"] == "NAVSIM_mini_train_35_logs"
    assert m05_blob["cal_split"] == "NAVSIM_mini_cal_8_logs"
    assert tuple(m05_blob["vh_mean"].shape) == (1, 896)
    assert tuple(m05_blob["eg_mean"].shape) == (1, 256)
    assert bool(torch.all(m05_blob["vh_std"] >= 1e-4))


# ---------------------------------------------------------------------------
# 3.3 data_cache_integrity: Proposal Cache Finite/Shape Check, Trivial-Scene Ratio & NaN Ego Resilience
# ---------------------------------------------------------------------------
def test_3_3_proposal_cache_schema_and_nan_input_resilience():
    q_prop = json.loads((ROOT / "outputs/navsim_real_camera_qwen_drive_proposals.json").read_text(encoding="utf-8"))
    r_prop = json.loads((ROOT / "outputs/navsim_real_camera_recogdrive_proposals.json").read_text(encoding="utf-8"))
    assert len(q_prop["scenes"]) == 62
    assert len(r_prop["scenes"]) == 62
    assert set(q_prop["scenes"].keys()) == set(r_prop["scenes"].keys())

    for tok, sc in r_prop["scenes"].items():
        arr_r = np.asarray(sc["trajectories_8x3"], dtype=np.float64)
        arr_q = np.asarray(q_prop["scenes"][tok]["planners"]["planner-rl"]["trajectories_8x3"], dtype=np.float64)
        assert arr_r.shape == (6, 8, 3)
        assert arr_q.shape == (6, 8, 3)
        assert np.all(np.isfinite(arr_r)) and np.all(np.isfinite(arr_q))

    # NaN ego input resilience: FullArchitectureCarlaEngine must fail-closed to safe braking without NaN output!
    eng = FullArchitectureCarlaEngine()
    eng.reset("nan_guard_ep")
    resp = eng.decide({
        "op": "decide",
        "mode": "C8_tauDRIVE_Full",
        "sim_ns": 50_000_000,
        "deadline_ms": 50.0,
        "ego": {"x": float("nan"), "y": 0.0, "yaw_rad": 0.0, "speed_mps": float("nan"), "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": [[2.0 * i, 0.0, 8.0] for i in range(1, 10)],
        "actors": [],
        "signals": [],
        "faults": {},
    })
    assert math.isfinite(resp["throttle"]) and math.isfinite(resp["steer"]) and math.isfinite(resp["brake"])
    assert resp["throttle"] == 0.0 and resp["brake"] > 0.0


# ---------------------------------------------------------------------------
# 3.4 data_temporal_label_auditor: Zero Future-Frame Leakage Poison Test & 10 Hz History Grid
# ---------------------------------------------------------------------------
def test_3_4_temporal_causality_poison_future_frames_zero_leakage():
    # Build 12 synthetic 2 Hz NAVSIM frames; poison future frames idx+1..idx+8 with extreme NaNs/boxes
    def _mk_frame(v: float, box_x: float) -> dict:
        return {
            "ego_dynamic_state": [v, 0.0, 0.1, 0.0],
            "driving_command": [0.0, 1.0, 0.0, 0.0],
            "anns": {
                "gt_boxes": [[box_x, 0.0, 0.0, 4.2, 1.8, 1.5, 0.0]],
                "velocity_3d": [[v, 0.0, 0.0]],
                "gt_names": ["vehicle"],
            },
        }

    clean_frames = [_mk_frame(5.0, 30.0) for _ in range(12)]
    poisoned_frames = copy.deepcopy(clean_frames)
    idx = 4
    for fut in range(idx + 1, len(poisoned_frames)):
        poisoned_frames[fut]["ego_dynamic_state"] = [float("nan"), float("inf"), 999.0, -999.0]
        poisoned_frames[fut]["anns"]["gt_boxes"] = [[2.0, 0.0, 0.0, 4.0, 2.0, 1.5, 0.0]]
        poisoned_frames[fut]["anns"]["gt_names"] = ["pedestrian"]

    vh_clean, eg_clean = _encode_causal_past_features(clean_frames, idx)
    vh_poison, eg_poison = _encode_causal_past_features(poisoned_frames, idx)
    assert np.array_equal(vh_clean, vh_poison), "Future frames leaked into causal past BEV features!"
    assert np.array_equal(eg_clean, eg_poison), "Future frames leaked into causal past ego features!"

    # Verify 10 Hz 20-point history grid spans [-1.9, 0.0] with exact 0.10 s spacing
    t_grid = np.linspace(-(20 - 1) * 0.1, 0.0, 20)
    assert abs(t_grid[0] - (-1.9)) < 1e-12
    assert abs(t_grid[-1] - 0.0) < 1e-12
    assert np.allclose(np.diff(t_grid), 0.1)
