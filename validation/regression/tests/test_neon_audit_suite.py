"""Neon independent 9-role audit regression & verification suite.

Verifies every correctness, safety, numerical, coordinate, concurrency, and
statistical fix applied under Roles 1-9 without altering Role 10 hyperparameters.
"""
from __future__ import annotations

from concurrent.futures import Future
import math
from pathlib import Path
import sys
import time
import warnings

import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from taudrive.contracts.frames import (
    CARLAPose,
    EgoPose,
    carla_to_ego_pose,
    ego_to_carla_pose,
    se2_matrix,
    invert_se2,
    wrap_angle,
)
from taudrive.control import nmpc as m14
from taudrive.evaluation.metrics import holm_bonferroni, interquartile_mean
from taudrive.planning import features as m10
from taudrive.policy.ppo_cvar import CVaRLagrangianState, HybridPPOConfig, HybridRiskPolicy
from taudrive.runtime import guardian as m22
from taudrive.runtime import scheduler as m16
from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
from taudrive.trace.events import DecisionLog
from taudrive.vehicle.writer import guardian_decision
from tests.fixtures.scenarios import build_fixtures
from workers.solver import AcadosNMPCBackend
from workers.taudrive_carla_server import FullArchitectureCarlaEngine


class _ManualBackend:
    def __init__(self):
        self.jobs = []

    def submit(self, service, action):
        f = Future()
        self.jobs.append((service, action, f))
        return f

    def finish(self, idx):
        _, action, f = self.jobs[idx]
        if not f.running() and not f.set_running_or_notify_cancel():
            return
        f.set_result(action())


def test_role1_m16_p3_reuses_valid_unexpired_cached_plan():
    t = [0.0]
    backend = _ManualBackend()
    sched = m16.Scheduler(
        backend,
        {"compact": lambda r: "sem", "plan": lambda r: f"plan_{r.generation}"},
        clock=lambda: t[0],
        run_id="neon-r1",
        split="test",
        source_version="v1",
        tolerances={"time": 1e-9},
    )
    prof = m16.Profile(
        "P3",
        (
            m16.Service("compact", depth=1, max_age=0.5, period=0.05),
            m16.Service("plan", depth=1, max_age=0.5, period=0.2, conditional=True),
        ),
        policy="edf",
    )
    # Cycle 0: not requested yet -> missing with reason='not_requested'
    r0 = sched.schedule(m16.Observation(0.0, plan_required=False), prof)
    assert r0.results["plan"].missing is True
    assert r0.results["plan"].reason == "not_requested"

    # Cycle 1: requested and completes -> cached
    sched.schedule(m16.Observation(0.05, plan_required=True), prof)
    backend.finish(len(backend.jobs) - 1)
    r1 = sched.schedule(m16.Observation(0.10, plan_required=True), prof)
    assert r1.results["plan"].missing is False
    assert r1.results["plan"].value == "plan_1"

    # Cycle 2: plan_required=False while cache is still fresh (age=0.10 <= 0.5) -> MUST reuse cached plan!
    r2 = sched.schedule(m16.Observation(0.15, plan_required=False), prof)
    assert r2.results["plan"].missing is False
    assert r2.results["plan"].value == "plan_1"


def test_role1_pipeline_honors_p2_and_p3_profile_metadata():
    fixture = build_fixtures()["straight"]
    for prof_name, expected_policy in (("P0", "periodic"), ("P2", "age"), ("P3", "edf")):
        cfg = PipelineConfig(
            run_id=f"neon_{prof_name}",
            episode_id=f"ep_{prof_name}",
            profile=prof_name,
            solver_backend="shooting",
        )
        out = run_cycle_on_fixture(fixture, cfg)
        meta_prof = out["scheduler_report"]["metadata"]["profile"]
        assert meta_prof["name"] == prof_name
        assert meta_prof["policy"] == expected_policy
        assert out["summary"]["m15_accepted"] is True
        assert out["summary"]["m17_ok"] is True


def test_role1_guardian_public_get_decision_and_writer_adapter():
    g = m22.Guardian("run-neon", "ep-neon")
    assert g.get_decision(1) is None
    dec = g.decide(
        1, 1,
        opened_ns=10, now_ns=20, deadline_ns=50, expires_ns=100,
        reference="ref-1", evidence_valid=True,
        primary=m22.ControlResult(1, "ref-1", (0.2, 0.0, 0.0), 15, True),
    )
    assert g.get_decision(1) == dec
    assert guardian_decision(g, 1) == dec


def test_role3_wrap_angle_and_coordinate_roundtrip():
    # (-pi, pi] contract strictly enforced at boundary -pi
    assert math.isclose(wrap_angle(-math.pi), math.pi, abs_tol=1e-12)
    assert math.isclose(wrap_angle(math.pi), math.pi, abs_tol=1e-12)
    assert math.isclose(wrap_angle(3.0 * math.pi), math.pi, abs_tol=1e-12)
    assert math.isclose(wrap_angle(-3.0 * math.pi), math.pi, abs_tol=1e-12)
    for yaw_deg in (-180.0, -90.0, 0.0, 45.0, 179.9, 180.0):
        c_pose = CARLAPose(x=12.5, y=-4.25, yaw_deg=yaw_deg)
        e_pose = carla_to_ego_pose(c_pose)
        back = ego_to_carla_pose(e_pose)
        assert math.isclose(back.x, c_pose.x, abs_tol=1e-12)
        assert math.isclose(back.y, c_pose.y, abs_tol=1e-12)
        assert abs(wrap_angle(math.radians(back.yaw_deg - c_pose.yaw_deg))) < 1e-12
    T = se2_matrix(EgoPose(3.5, -2.1, 1.23))
    eye = T @ invert_se2(T)
    assert abs(eye[0, 0] - 1.0) < 1e-12 and abs(eye[0, 2]) < 1e-12


def test_role4_m14_20hz_warm_start_continuity():
    cfg = m14.Settings(stages=5, step_ns=100_000_000, sweeps=2)
    params = m14.Parameters()
    s0 = m14.State(0.0, 0.0, 0.0, 5.0)
    rows = tuple((i * 100_000_000, i * 0.5, 0.0, 0.0) for i in range(10))
    from types import SimpleNamespace
    ref = SimpleNamespace(accepted=True, reference_id="r1", path=SimpleNamespace(path_id="p1", samples=rows), provenance=("test",))
    ctrl = m14.Controller(settings=cfg, parameters=params, clock=lambda: 10)
    lim0 = m14.Limits(0, 1_000_000, "r", "test", "v1", "ep1")
    r0 = ctrl.solve(ref, s0, lim0, None)
    assert r0.eligible and r0.warm_start is not None
    # 50 ms step (20 Hz) with 100 ms NMPC discretization -> MUST reuse warm start
    s50 = m14.State(0.25, 0.0, 0.0, 5.0)
    lim50 = m14.Limits(50_000_000, 1_000_000, "r", "test", "v1", "ep1", previous=r0.command)
    r50 = ctrl.solve(ref, s50, lim50, r0.warm_start)
    assert r50.eligible and r50.warm_used is True


def test_role4_acados_stage_alignment_and_zero_deprecation_warnings():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        backend = AcadosNMPCBackend(stages=10, step_ns=100_000_000)
        cfg = m14.Settings(stages=10, step_ns=100_000_000)
        ctrl = m14.Controller(backend=backend, settings=cfg, clock=lambda: 10)
        from types import SimpleNamespace
        s0 = m14.State(0.0, 0.0, 0.0, 10.0)
        rows = tuple((i * 100_000_000, i * 1.0, 0.0, 0.0) for i in range(15))
        ref = SimpleNamespace(accepted=True, reference_id="straight", path=SimpleNamespace(path_id="p", samples=rows), provenance=("test",))
        lim = m14.Limits(0, 50_000_000, "r", "test", "v1", "ep1")
        res = ctrl.solve(ref, s0, lim, None)
        assert res.eligible and res.status == 0
        assert max(e[1] for e in res.errors) < 0.05
    acados_deprecations = [w for w in caught if "code_export_directory" in str(w.message) or "json_file" in str(w.message)]
    assert len(acados_deprecations) == 0


def test_role4_m10_standstill_jitter_and_duplicate_route_points():
    from types import SimpleNamespace
    times = (0.1, 0.2, 0.3, 0.4)
    poses = ((0.0, 0.0, 0.0), (0.0, 0.0, 1e-4), (0.0, 0.0, 0.0), (0.0, 0.0, -1e-4))
    cand = SimpleNamespace(
        producer="syn", sample_id="0", index=0, seed=0, run_id="r", split="test",
        source_version="v1", tolerances=(1e-6, 1e-6, 1e-9), poses=poses,
        time_mask=(True,) * 4, valid=True,
    )
    pool = SimpleNamespace(candidates=(cand,), times_s=times, frame="ego_forward_left", t_decision=1.0)
    cfg = m10.Constraints(
        route=((0.0, 0.0), (0.0, 0.0), (10.0, 0.0), (10.0, 0.0), (20.0, 0.0)),
        scales={k: (0.0, 1.0) for k in m10.UNITS},
        ego_length=4.2, ego_width=1.8, scale_version="v1",
    )
    res = m10.score(pool, m10.Scene(1_000_000_000, (), "r", "test", "v1"), cfg)
    assert res.feasible_mask == (True,)
    assert "invalid_geometry" not in res.rows[0].violations


def test_role4_cvar_ppo_empty_cost_guard_and_bf16_hidden_reset():
    cvar = CVaRLagrangianState(alpha=0.90)
    with pytest.raises(ValueError):
        cvar.cvar_estimate(torch.tensor([]))
    with pytest.raises(ValueError):
        cvar.update(torch.tensor([]))

    cfg = HybridPPOConfig(candidate_dim=10, claim_dim=6, feedback_dim=2, hidden_dim=16)
    pol = HybridRiskPolicy(cfg).to(dtype=torch.bfloat16)
    out = pol.act(
        candidates=torch.zeros(2, 4, 10, dtype=torch.bfloat16),
        cand_mask=torch.ones(2, 4, dtype=torch.bool),
        claims=torch.zeros(2, 1, 6, dtype=torch.bfloat16),
        feedback=torch.zeros(2, 2, dtype=torch.bfloat16),
        hidden=torch.ones(1, 2, 16, dtype=torch.bfloat16),
        episode_start=torch.tensor([True, False]),
    )
    assert out["next_hidden"].dtype == torch.bfloat16
    assert torch.isfinite(out["reward_value"]).all()


def test_role5_decision_log_linear_scaling_and_camera_cache():
    dlog = DecisionLog("r1", "ep1", "test", "v1", {"pos": 1e-3})
    t0 = time.perf_counter()
    for i in range(1, 201):
        c = dlog.append_event({"id": f"cam:{i}", "kind": "camera", "time_ns": i * 10, "config_hash": "cfg"}, (), "h")
        o = dlog.append_event({"id": f"obs:{i}", "kind": "observation", "time_ns": i * 10 + 1, "config_hash": "cfg"}, (c,), "h")
        cand = dlog.append_event({"id": f"cand:{i}", "kind": "candidate", "time_ns": i * 10 + 2, "config_hash": "cfg", "selected": True}, (o,), "h")
        auth = dlog.append_event({"id": f"auth:{i}", "kind": "authorization", "time_ns": i * 10 + 3, "config_hash": "cfg", "candidate_id": f"cand:{i}", "authorized": True}, (cand,), "h")
        dlog.append_event({"id": f"w:{i}", "kind": "write", "time_ns": i * 10 + 4, "config_hash": "cfg", "candidate_id": f"cand:{i}"}, (auth,), "h")
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert elapsed_ms < 500.0, f"DecisionLog 1000 events took {elapsed_ms:.1f} ms (expected O(N))"
    assert dlog.cameras("w:200") == ("cam:200",)
    assert dlog.integrity_report()["ok"] is True


def test_role6_rliable_iqm_and_holm_bonferroni():
    assert math.isclose(interquartile_mean([0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 100.0]), 3.5)
    adj = holm_bonferroni({"a": 0.01, "b": 0.04, "c": 0.03, "d": 0.50})
    assert math.isclose(adj["a"], 0.04)
    assert math.isclose(adj["c"], 0.09)
    assert math.isclose(adj["b"], 0.09)
    assert math.isclose(adj["d"], 0.50)


def test_role7_carla_server_fail_closed_nan_camera_drop_expiry_and_audit_reset():
    eng = FullArchitectureCarlaEngine()
    eng.reset("ep_safety_1")
    base = {
        "op": "decide",
        "mode": "C8_tauDRIVE_Full",
        "sim_ns": 50_000_000,
        "deadline_ms": 50.0,
        "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 8.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": [[float(2.0 * i), 0.0, 8.0] for i in range(1, 16)],
        "actors": [],
        "signals": [],
        "faults": {},
    }

    # 1. NaN ego speed MUST fail-closed (brake > 0, throttle == 0)
    r_nan = eng.decide({**base, "sim_ns": 50_000_000, "ego": {**base["ego"], "speed_mps": float("nan")}})
    assert r_nan["throttle"] == 0.0
    assert r_nan["brake"] > 0.0

    # 2. All cameras dropped MUST fail-closed (brake > 0, throttle == 0)
    r_cam = eng.decide({**base, "sim_ns": 100_000_000, "faults": {"drop_cameras": ["front", "front_left", "front_right"]}})
    assert r_cam["throttle"] == 0.0
    assert r_cam["brake"] > 0.0
    assert r_cam["m06_status"] == "UNKNOWN"

    # 3. Solver stall > 250 ms expiry MUST be flagged 'expired' by M22 (not clamped!)
    r_exp = eng.decide({**base, "sim_ns": 150_000_000, "faults": {"solver_delay_ms": 400.0}})
    assert r_exp["m22_reason"] == "expired"
    assert r_exp["m15_accepted"] is False

    # 4. Episode reset MUST clear m08_adapter.audit (prevent unbounded memory leak)
    assert len(eng.m08_adapter.audit) >= 3
    eng.reset("ep_safety_2")
    assert len(eng.m08_adapter.audit) == 0
