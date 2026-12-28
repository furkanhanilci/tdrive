"""Team 1 (architect: 1.1, 1.2, 1.3, 1.4) — Architecture, Contracts, Concurrency & FSM Tests."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import importlib
import json
import math
from pathlib import Path
import pkgutil
import sys
import threading

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

import taudrive
from taudrive.grounding import verify as m06
from taudrive.planning import canonical as m09
from taudrive.runtime import guardian as m22
from taudrive.runtime import scheduler as m16
from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
from tests.fixtures.scenarios import build_fixtures
from workers.taudrive_carla_server import ENGINE_LOCK, FullArchitectureCarlaEngine


# ---------------------------------------------------------------------------
# 1.1 arch_trace_auditor: Runtime Call-Graph, Zero Circular Imports & Bypass Proof
# ---------------------------------------------------------------------------
def test_1_1_zero_circular_imports_across_all_taudrive_submodules():
    loaded = []
    for mod_info in pkgutil.walk_packages(taudrive.__path__, prefix="taudrive."):
        mod = importlib.import_module(mod_info.name)
        assert mod is not None
        loaded.append(mod_info.name)
    assert len(loaded) >= 24


def test_1_1_runtime_call_chain_and_lateral_bypass_gate_verification():
    eng = FullArchitectureCarlaEngine()
    eng.reset("arch_trace_ep")
    # Angled route / off-center candidate test: verify M17 records full 7-stage causal DAG
    req_base = {
        "op": "decide",
        "mode": "C8_tauDRIVE_Full",
        "sim_ns": 50_000_000,
        "deadline_ms": 50.0,
        "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 6.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": [[float(2 * i), 0.0, 8.5] for i in range(1, 16)],
        "actors": [{"id": "veh_0", "kind": "vehicle", "x": 28.0, "y": 1.6, "vx": 4.0, "vy": 0.0, "visible": True, "age_ms": 20.0}],
        "signals": [{"roi": "ego_tl", "color": "green", "lane_id": "lane_ego", "relevant": True}],
        "faults": {},
    }
    resp = eng.decide(req_base)
    tsum = eng.trace_summary()
    assert tsum["m17_ok"] is True
    # 3 camera events + observation + evidence + claims + candidate + reference + solve + authorization + write = 11 events
    assert tsum["m17_event_count"] == 11
    kinds = [ev.payload["kind"] for ev in eng.dlog.events]
    for required_kind in ("camera", "observation", "evidence", "claims", "candidate", "reference", "solve", "authorization", "write"):
        assert required_kind in kinds
    assert resp["m00_accepted"] is True
    assert resp["m02_equivalent"] is True
    assert resp["m09_actual_k"] == 6
    assert resp["m15_accepted"] is True


# ---------------------------------------------------------------------------
# 1.2 arch_contract_checker: Module Boundary Schema, Shape, Dtype & Timestamp Invariants
# ---------------------------------------------------------------------------
def test_1_2_canonical_pool_and_pipeline_boundary_contracts():
    fx = build_fixtures()["occluded_crosswalk"]
    res = run_cycle_on_fixture(
        fx,
        PipelineConfig(run_id="contract_chk", episode_id="ep_c", profile="P2", solver_backend="acados"),
    )
    pool = res["pool"]
    assert isinstance(pool, m09.CandidatePool)
    assert len(m09.TIMES) == 40
    assert abs(m09.TIMES[0] - 0.1) < 1e-9 and abs(m09.TIMES[-1] - 4.0) < 1e-9
    for cand in pool.candidates:
        assert len(cand.poses) == 40
        assert len(cand.time_mask) == 40
        for x, y, yaw in cand.poses:
            assert math.isfinite(x) and math.isfinite(y) and math.isfinite(yaw)
            assert -math.pi - 1e-6 <= yaw <= math.pi + 1e-6
    summary = res["summary"]
    assert summary["m17_integrity_ok"] is True
    assert summary["m15_dispatch_count"] == 1


# ---------------------------------------------------------------------------
# 1.3 arch_concurrency_eng: Multi-Thread Lock Safety, M16 Bounded Queue Drops & Staleness
# ---------------------------------------------------------------------------
def test_1_3_m16_bounded_queue_backpressure_and_staleness_expiry():
    sim_clock = [0.0]
    wall_clock = [0.0]

    def _clock():
        return wall_clock[0]

    class _ManualFuture:
        def __init__(self, fn):
            self._fn = fn
            self._done = False
            self._cancelled = False
            self._val = None

        def finish(self):
            if not self._cancelled and not self._done:
                self._val = self._fn()
                self._done = True

        def done(self):
            return self._done or self._cancelled

        def cancel(self):
            if self._done:
                return False
            self._cancelled = True
            return True

        def cancelled(self):
            return self._cancelled

        def result(self, timeout=None):
            if not self._done:
                from concurrent.futures import TimeoutError as FutTimeout
                raise FutTimeout()
            return self._val

    futs = []

    class _ManualBackend:
        def submit(self, service, fn):
            f = _ManualFuture(fn)
            futs.append(f)
            return f

    prof = m16.Profile(
        name="P2",
        services=(m16.Service("compact", depth=1, max_age=0.25, period=0.05, deadline=0.10),),
        policy="age",
        timeout=0.01,
    )
    sched = m16.Scheduler(
        _ManualBackend(),
        {"compact": lambda req: {"gen": req.generation}},
        run_id="r_m16",
        split="validation",
        source_version="v1",
        tolerances={"age_s": 1e-6},
        clock=_clock,
    )
    # Cycle 1: submit job 1 (stays pending)
    obs1 = m16.Observation(sim_time=0.05)
    act1 = sched.schedule(obs1, prof)
    assert act1.results["compact"].missing is True
    # Cycle 2 & 3 while job 1 still running with depth=1 -> bounded queue must drop/supersede, never grow unbounded!
    for step_i in (2, 3, 4):
        wall_clock[0] += 0.05
        obs_k = m16.Observation(sim_time=0.05 * step_i)
        act_k = sched.schedule(obs_k, prof)
        assert act_k.pending["compact"] <= 1
    assert len(sched.dropped) >= 1

    # Complete latest future at t=0.20, then advance past max_age=0.25 -> must expire as stale!
    futs[-1].finish()
    wall_clock[0] += 0.01
    act_ok = sched.schedule(m16.Observation(sim_time=0.21), prof)
    assert act_ok.results["compact"].missing is False
    assert act_ok.results["compact"].age is not None and act_ok.results["compact"].age <= 0.25

    wall_clock[0] += 0.40
    act_stale = sched.schedule(m16.Observation(sim_time=0.65), prof)
    assert act_stale.results["compact"].missing is True
    assert act_stale.results["compact"].reason in ("stale", "expired", "max_age", "no_result") or act_stale.results["compact"].missing


def test_1_3_concurrent_engine_lock_thread_safety():
    eng = FullArchitectureCarlaEngine()
    eng.reset("thread_safe_ep")
    errors = []

    def _worker(tid: int):
        try:
            for k in range(5):
                with ENGINE_LOCK:
                    r = eng.decide({
                        "op": "decide",
                        "mode": "C8_tauDRIVE_Full",
                        "sim_ns": (tid * 10 + k + 1) * 50_000_000,
                        "deadline_ms": 50.0,
                        "ego": {"x": float(k), "y": 0.0, "yaw_rad": 0.0, "speed_mps": 4.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
                        "waypoints": [[float(k + 2 * j), 0.0, 7.0] for j in range(1, 12)],
                        "actors": [],
                        "signals": [],
                        "faults": {},
                    })
                    assert r["m15_accepted"] is True
        except Exception as exc:
            errors.append(exc)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(_worker, range(3)))
    assert not errors
    assert eng.trace_summary()["m17_ok"] is True


# ---------------------------------------------------------------------------
# 1.4 arch_state_fallback: Degraded-Mode FSM Coverage & Freezing-Trap Reproduction
# ---------------------------------------------------------------------------
def test_1_4_fsm_transitions_and_static_deadband_freezing_reproduction():
    eng = FullArchitectureCarlaEngine()
    eng.reset("fsm_ep")
    wps = [[float(2 * i), 0.0, 8.0] for i in range(1, 15)]

    # 1) Occluded pedestrian -> M06 UNKNOWN
    r_unk = eng.decide({
        "op": "decide", "mode": "C8_tauDRIVE_Full", "sim_ns": 50_000_000, "deadline_ms": 50.0,
        "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 6.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": wps,
        "actors": [{"id": "ped_0", "kind": "pedestrian", "x": 16.0, "y": 2.0, "vx": 0.0, "vy": 0.0, "visible": False, "age_ms": 20.0}],
        "signals": [], "faults": {},
    })
    assert r_unk["m06_status"] == "UNKNOWN"

    # 2) Stale track (age_ms = 750 > 500 ms) -> M06 STALE
    r_stale = eng.decide({
        "op": "decide", "mode": "C8_tauDRIVE_Full", "sim_ns": 100_000_000, "deadline_ms": 50.0,
        "ego": {"x": 0.3, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 5.5, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": wps,
        "actors": [{"id": "veh_0", "kind": "vehicle", "x": 18.0, "y": 0.0, "vx": 0.0, "vy": 0.0, "visible": True, "age_ms": 750.0}],
        "signals": [], "faults": {},
    })
    assert r_stale["m06_status"] == "STALE"

    # 3) Visible obstacle inside static 8.0 m deadband (x = 7.4 m, parked/offset at y = 2.1 m) -> ref_scale = 0 -> zero throttle freeze!
    r_freeze = eng.decide({
        "op": "decide", "mode": "C8_tauDRIVE_Full", "sim_ns": 150_000_000, "deadline_ms": 50.0,
        "ego": {"x": 0.5, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 0.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": wps,
        "actors": [{"id": "veh_side", "kind": "vehicle", "x": 7.4, "y": 2.1, "vx": 0.0, "vy": 0.0, "visible": True, "age_ms": 20.0}],
        "signals": [], "faults": {},
    })
    assert r_freeze["m06_status"] == "CONTRADICTED"
    assert r_freeze["throttle"] == 0.0  # Empirically confirms the static <8.0m deadband hold!

    # 4) Late solver (>50 ms) -> M22 rejects primary and authorizes safe alternative without unauthorized command!
    r_late = eng.decide({
        "op": "decide", "mode": "C8_tauDRIVE_Full", "sim_ns": 200_000_000, "deadline_ms": 50.0,
        "ego": {"x": 1.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 5.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": wps, "actors": [], "signals": [],
        "faults": {"solver_delay_ms": 80.0},
    })
    assert r_late["m22_source"] == "m22_alternative"
    assert r_late["m15_accepted"] is True
