"""Core regression tests for audit fixes across Teams 1-9 & 13 (strictly isolated in tests/audit_carbon/)."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from experiments.carla_extended_campaign import classify_carla_outcome
from experiments.e6_real_navsim_cvar_ppo import _cvar, rollout_policy
from experiments.e8_control_benchmark import kinematic_mpc_backend, run_closed_loop
from experiments.faz0_lock_protocol import audit_session_split_leakage, extract_recording_session_id
from taudrive.contracts.env_config import (
    build_repro_metadata,
    lock_all_seeds,
    resolve_cuda_device,
    verify_frozen_test_split_untouched,
)
from taudrive.control import nmpc as m14
from taudrive.policy.ppo_cvar import CVaRLagrangianState, HybridPPOConfig, HybridRiskPolicy, ppo_cvar_loss
from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
from tests.fixtures.scenarios import build_fixtures
from workers.solver import AcadosNMPCBackend
from workers.taudrive_carla_server import FullArchitectureCarlaEngine


def test_m15_carla_single_writer_no_post_write_mutation():
    eng = FullArchitectureCarlaEngine()
    eng.reset("test_single_writer_exact")
    req = {
        "op": "decide",
        "mode": "C8_tauDRIVE_Full",
        "sim_ns": 50_000_000,
        "deadline_ms": 50.0,
        "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 2.0, "yaw_rate_rps": 0.15, "accel_mps2": 0.0},
        "waypoints": [[2.0 * i, 0.0, 8.0] for i in range(1, 15)],
        "actors": [],
        "signals": [],
        "faults": {},
    }
    resp = eng.decide(req)
    sent = eng.writer.records[-1].sent
    assert sent is not None
    assert abs(resp["throttle"] - round(float(sent[0]), 4)) < 1e-6
    assert abs(resp["steer"] - round(float(sent[1]), 4)) < 1e-6
    assert abs(resp["brake"] - round(float(sent[2]), 4)) < 1e-6


def test_pipeline_manifest_records_git_commits_and_profile_spec():
    fixture = build_fixtures()["straight"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp) / "p2"
        run_cycle_on_fixture(
            fixture,
            PipelineConfig(run_id="r_manifest", episode_id="ep_m", profile="P2", solver_backend="shooting"),
            output_dir=out_dir,
        )
        manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
        assert len(manifest["git_commits"]) >= 15
        assert manifest["environment"]["profile_spec"]["name"] == "P2"


def test_kinematic_mpc_straight_road_solves_without_ipopt_bound_rejection():
    res = run_closed_loop("C01_straight_10mps", "Kinematic_MPC", kinematic_mpc_backend, sim_steps=15)
    assert res["solve_rate"] > 0.9, f"Expected >90% solve rate on straight road, got {res['solve_rate']}"
    assert res["min_clearance_m"] == ""


def test_acados_param_signature_distinguishes_custom_vehicle_parameters():
    p_nom = m14.Parameters()
    p_low = m14.Parameters(cf=31500.0, cr=33750.0)
    lim = m14.Limits(decision_ns=0, deadline_ns=500_000_000, run_id="r", split="val", source_version="v1", episode="e")
    cfg = m14.Settings()
    s0 = m14.State(x=0.0, y=0.0, yaw=0.0, vx=8.0)
    targs = tuple((i * 100_000_000, float(i), 0.0, 0.0, 8.0) for i in range(11))
    seed = tuple(m14.Input() for _ in range(10))
    prob1 = m14.Problem(initial=s0, targets=targs, parameters=p_nom, settings=cfg, limits=lim, seed=seed, evaluate=lambda _u: None)
    prob2 = m14.Problem(initial=s0, targets=targs, parameters=p_low, settings=cfg, limits=lim, seed=seed, evaluate=lambda _u: None)
    assert AcadosNMPCBackend._param_signature(prob1) != AcadosNMPCBackend._param_signature(prob2)


def test_cvar_ppo_rollout_preserves_recurrent_hidden_unity_ratio():
    lock_all_seeds(7)
    cfg = HybridPPOConfig(candidate_dim=10, claim_dim=6, feedback_dim=2, hidden_dim=32)
    policy = HybridRiskPolicy(cfg)
    rng = np.random.default_rng(7)
    fake_ep = [
        {
            "cands": rng.normal(size=(6, 10)).astype(np.float32),
            "claims": rng.normal(size=(3, 6)).astype(np.float32),
            "rewards": np.linspace(1.0, 0.2, 6),
            "costs": np.linspace(2.0, 0.0, 6),
            "progress": np.ones(6) * 0.8,
            "collisions": np.zeros(6),
        }
        for _ in range(6)
    ]
    ro = rollout_policy(policy, [fake_ep, fake_ep], device="cpu", seed=7)
    assert "hidden" in ro["batch"]
    assert ro["batch"]["hidden"].shape == (1, 12, 32)
    lag = CVaRLagrangianState(alpha=0.90, cost_limit_d=2.0)
    _, metrics = ppo_cvar_loss(policy, ro["batch"], lag)
    assert abs(metrics["mean_ratio"] - 1.0) < 1e-5


def test_rockafellar_uryasev_cvar_eliminates_discrete_tie_bias():
    costs = np.array([0.0] * 9 + [10.0])
    _, cvar80, _ = _cvar(costs, 0.80)
    assert abs(cvar80 - 5.0) < 1e-6


def test_carla_zero_progress_never_marked_driving_success():
    s_stop, r_comp, d_succ, p_fail = classify_carla_outcome(
        scenario="C04_LeadBrake_15m",
        progress_pct=5.17,
        distance_m=5.02,
        n_col=0,
        n_li=0,
        min_clearance=9.85,
    )
    assert s_stop == 1
    assert r_comp == 0
    assert d_succ == 0
    assert p_fail == "freezing_standstill"


def test_session_origin_leakage_and_frozen_test_split_guardrail():
    assert extract_recording_session_id("2021.07.16.18.06.21_veh-38_04933_05307") == "2021.07.16.18.06.21_veh-38"
    manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
    leaks = audit_session_split_leakage(manifest["navsim_mini"]["logs"])
    assert len(leaks) == 6
    verify_frozen_test_split_untouched("NAVSIM_mini_validation_7_logs")
    with pytest.raises(ValueError, match="CRITICAL PROTOCOL VIOLATION"):
        verify_frozen_test_split_untouched("NAVSIM_mini_test_12_logs")
    meta = build_repro_metadata(42, {"check": True})
    assert len(meta["git_commits"]) >= 8
    assert resolve_cuda_device() in ("cpu", "cuda:0", "cuda:1")
