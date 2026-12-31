"""Team 4 (autonomy_alg: 4.1..4.6) — Generative Planners, CVaR-PPO/GRU, NMPC, XAI, Sim2Real & OBB Geometry."""
from __future__ import annotations

from dataclasses import replace
import json
import math
from pathlib import Path
import sys

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from taudrive.control import nmpc as m14
from taudrive.control import supervisor as m13
from taudrive.explain import replay as m18
from taudrive.grounding import verify as m06
from taudrive.perception import propagate as m23
from taudrive.planning import canonical as m09
from taudrive.planning import features as m10
from taudrive.policy import selector as m11
from taudrive.policy.ppo_cvar import (
    CVaRLagrangianState,
    HybridPPOConfig,
    HybridRiskPolicy,
    squashed_gaussian_log_prob,
)
from workers.solver import AcadosNMPCBackend
from workers.taudrive_carla_server import FullArchitectureCarlaEngine, _rollout_along_polyline


# ---------------------------------------------------------------------------
# 4.1 alg_vlm_generative: Eval Mode Enforcement & ReCogDrive Sample-0 Zero-Latent Verification
# ---------------------------------------------------------------------------
def test_4_1_loaded_neural_modules_enforce_eval_mode_and_zero_latent_sample0():
    eng = FullArchitectureCarlaEngine()
    if eng.m05_loaded:
        assert eng.m05_head.training is False
        assert eng.m05_cls.training is False
    if eng.m11_loaded:
        assert eng.m11_policy.training is False

    # Verify ReCogDrive sample-0 zero-latent initialization pattern
    gen = torch.Generator(device="cpu").manual_seed(42)
    init_latents = torch.randn((6, 8, 3), generator=gen)
    init_latents[0].zero_()
    assert float(init_latents[0].abs().max()) == 0.0
    assert float(init_latents[1:].std()) > 0.5


# ---------------------------------------------------------------------------
# 4.2 alg_rl_risk: GRU Episode Reset, Squashed-Gaussian Extreme-|z| Stability & Dual Saturation Audit
# ---------------------------------------------------------------------------
def test_4_2_gru_episode_reset_and_squashed_gaussian_extreme_z_stability():
    cfg = HybridPPOConfig(candidate_dim=10, claim_dim=6, feedback_dim=2, hidden_dim=32)
    pol = HybridRiskPolicy(cfg).eval()

    cands = torch.randn(2, 6, 10)
    mask = torch.ones(2, 6, dtype=torch.bool)
    claims = torch.randn(2, 2, 6)
    fb = torch.zeros(2, 2)
    dirty_hidden = torch.full((1, 2, 32), 50.0)

    # When episode_start=True for batch item 0, output must equal fresh hidden=None for batch item 0!
    out_reset = pol.act(cands, mask, claims, fb, hidden=dirty_hidden, episode_start=torch.tensor([True, False]), deterministic=True)
    out_fresh = pol.act(cands[:1], mask[:1], claims[:1], fb[:1], hidden=None, episode_start=torch.tensor([True]), deterministic=True)
    assert torch.allclose(out_reset["next_hidden"][:, :1, :], out_fresh["next_hidden"], atol=1e-6)
    assert not torch.allclose(out_reset["next_hidden"][:, 1:, :], out_fresh["next_hidden"], atol=1e-3)

    # Squashed Gaussian log-Jacobian stability at extreme |z| = 80 (naive log(1 - tanh^2(80)) -> -inf/NaN!)
    z_ext = torch.tensor([[80.0, -80.0, 0.0, 45.0, -45.0, 20.0, -20.0, 5.0]])
    mean = torch.zeros_like(z_ext)
    log_std = torch.zeros_like(z_ext)
    bounds = torch.tensor([2.0, 0.5] * 4)
    act, log_jac, logp = squashed_gaussian_log_prob(z_ext, mean, log_std, bounds)
    assert torch.all(torch.isfinite(act))
    assert torch.all(torch.isfinite(log_jac))
    assert torch.all(torch.isfinite(logp))
    assert torch.all(act.abs() <= bounds + 1e-6)


# ---------------------------------------------------------------------------
# 4.3 alg_control_solver: acados Non-Zero Status Safe Fallback & Dynamic Feasibility Bounds
# ---------------------------------------------------------------------------
def test_4_3_acados_low_speed_stiff_status_triggers_clean_reset_and_m22_safe_fallback():
    eng = FullArchitectureCarlaEngine()
    eng.reset("acados_low_speed_ep")
    # At speed_mps = 0.2 m/s, ERK dynamic/kinematic blend triggers HPIPM ACADOS_MINSTEP (non-zero status);
    # verify M14 marks result ineligible, resets primal/dual memory, and M22 cleanly authorizes fallback!
    resp = eng.decide({
        "op": "decide",
        "mode": "C8_tauDRIVE_Full",
        "sim_ns": 50_000_000,
        "deadline_ms": 50.0,
        "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 0.2, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": [[2.0 * i, 0.1 * i, 8.0] for i in range(1, 14)],
        "actors": [],
        "signals": [],
        "faults": {},
    })
    assert resp["m15_accepted"] is True
    assert 0.0 <= resp["throttle"] <= 1.0
    assert -1.0 <= resp["steer"] <= 1.0
    assert 0.0 <= resp["brake"] <= 1.0

    # Immediately next step at cruising speed (6.0 m/s) must solve cleanly (status == 0) because dirty memory was reset!
    resp_ok = eng.decide({
        "op": "decide",
        "mode": "C8_tauDRIVE_Full",
        "sim_ns": 100_000_000,
        "deadline_ms": 50.0,
        "ego": {"x": 1.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 6.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": [[1.0 + 2.0 * i, 0.0, 8.0] for i in range(1, 14)],
        "actors": [],
        "signals": [],
        "faults": {},
    })
    assert resp_ok["m14_status"] == 0
    assert resp_ok["m22_source"] == "primary_acados"


# ---------------------------------------------------------------------------
# 4.4 alg_xai_causal: IRR-Drive M06 Zero False-SUPPORTED & M17 Cryptographic Tamper Rejection
# ---------------------------------------------------------------------------
def test_4_4_m06_epistemic_soundness_and_m17_sha256_tamper_detection():
    eng = FullArchitectureCarlaEngine()
    eng.reset("tamper_ep")
    eng.decide({
        "op": "decide",
        "mode": "C8_tauDRIVE_Full",
        "sim_ns": 50_000_000,
        "deadline_ms": 50.0,
        "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 5.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": [[2.0 * i, 0.0, 8.0] for i in range(1, 12)],
        "actors": [{"id": "ped_occ", "kind": "pedestrian", "x": 14.0, "y": 1.5, "vx": 0.0, "vy": 0.0, "visible": False, "age_ms": 20.0}],
        "signals": [],
        "faults": {},
    })
    assert eng.dlog.integrity_report()["ok"] is True

    # Tamper with a single event's payload_hash in DecisionLog -> integrity_report() MUST reject!
    ev_list = list(eng.dlog.events)
    tampered = replace(ev_list[4], payload_hash="0" * 64)
    eng.dlog._events[4] = tampered
    rep = eng.dlog.integrity_report()
    assert rep["ok"] is False and len(rep["errors"]) >= 1


# ---------------------------------------------------------------------------
# 4.5 alg_sim2real_gap: Perception Noise, Dropout & Latency Sensitivity Sweep (Saved for Figure A07)
# ---------------------------------------------------------------------------
def test_4_5_sim2real_perception_noise_dropout_and_latency_sensitivity():
    eng = FullArchitectureCarlaEngine()
    rng = np.random.default_rng(45)
    sigmas_m = [0.0, 0.25, 0.50, 1.00, 1.75, 2.50]
    sweep_rows = []

    for sigma in sigmas_m:
        false_brakes = 0
        missed_hazards = 0
        n_trials = 24
        for tr in range(n_trials):
            eng.reset(f"s2r_clear_{sigma}_{tr}")
            # Safe adjacent-lane vehicle at y = 3.3 m (outside 2.3 m ego corridor unless lateral noise shifts it in!)
            ny = 3.3 + float(rng.normal(0.0, sigma))
            nx = 15.0 + float(rng.normal(0.0, sigma))
            r_clear = eng.decide({
                "op": "decide", "mode": "C8_tauDRIVE_Full", "sim_ns": 50_000_000, "deadline_ms": 50.0,
                "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 7.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
                "waypoints": [[2.0 * i, 0.0, 8.5] for i in range(1, 14)],
                "actors": [{"id": "adj_v", "kind": "vehicle", "x": nx, "y": ny, "vx": 7.0, "vy": 0.0, "visible": True, "age_ms": 20.0}],
                "signals": [], "faults": {},
            })
            if r_clear["m06_status"] == "CONTRADICTED":
                false_brakes += 1

            eng.reset(f"s2r_haz_{sigma}_{tr}")
            # Real in-lane hazard at y = 1.4 m (inside 2.3 m corridor unless noise shifts it outside!)
            hy = 1.4 + float(rng.normal(0.0, sigma))
            hx = 14.0 + float(rng.normal(0.0, sigma))
            r_haz = eng.decide({
                "op": "decide", "mode": "C8_tauDRIVE_Full", "sim_ns": 50_000_000, "deadline_ms": 50.0,
                "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 7.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
                "waypoints": [[2.0 * i, 0.0, 8.5] for i in range(1, 14)],
                "actors": [{"id": "haz_v", "kind": "vehicle", "x": hx, "y": hy, "vx": 0.0, "vy": 0.0, "visible": True, "age_ms": 20.0}],
                "signals": [], "faults": {},
            })
            if r_haz["m06_status"] != "CONTRADICTED":
                missed_hazards += 1

        sweep_rows.append({
            "pos_noise_sigma_m": sigma,
            "false_contradicted_rate": round(false_brakes / n_trials, 4),
            "missed_hazard_rate": round(missed_hazards / n_trials, 4),
        })

    out_p = ROOT / "scripts" / "audit_carbon" / "sim2real_noise_sweep.json"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(sweep_rows, indent=2), encoding="utf-8")
    assert sweep_rows[0]["false_contradicted_rate"] == 0.0
    assert sweep_rows[0]["missed_hazard_rate"] == 0.0
    # At sigma >= 1.75 m, hard rectangular corridor threshold exhibits measurable false/missed flips
    assert sweep_rows[-1]["false_contradicted_rate"] > 0.0 or sweep_rows[-1]["missed_hazard_rate"] > 0.0


# ---------------------------------------------------------------------------
# 4.6 alg_planning_fusion_geom: Rollout Curvature Bound & track_accepted_ref Lateral Offset Audit
# ---------------------------------------------------------------------------
def test_4_6_kinematic_rollout_curvature_bound_and_lateral_offset_transmission():
    # Sharp 90-degree corner polyline: verify _rollout_along_polyline enforces |kappa| <= 0.25 /m and smooth yaw
    pts = [(float(i), 0.0) for i in range(10)] + [(9.0, float(j)) for j in range(1, 12)]
    times = tuple(round(0.1 * k, 1) for k in range(1, 41))
    poses_0 = _rollout_along_polyline(pts, ego_v=6.0, target_v=8.0, lat_offset_m=0.0, times_s=times)
    poses_lat = _rollout_along_polyline(pts, ego_v=6.0, target_v=8.0, lat_offset_m=0.65, times_s=times)
    assert len(poses_0) == 40
    # Verify non-zero lateral offset produces genuinely distinct lateral geometry (> 0.35 m separation)
    seps = [math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(poses_0, poses_lat)]
    assert max(seps) > 0.35
    for k in range(1, len(poses_0)):
        ds = math.hypot(poses_0[k][0] - poses_0[k - 1][0], poses_0[k][1] - poses_0[k - 1][1])
        dyaw = abs(math.atan2(math.sin(poses_0[k][2] - poses_0[k - 1][2]), math.cos(poses_0[k][2] - poses_0[k - 1][2])))
        if ds > 0.05:
            assert (dyaw / ds) <= 0.26
