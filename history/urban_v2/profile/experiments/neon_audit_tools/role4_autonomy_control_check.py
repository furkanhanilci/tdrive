"""Role 4 (autonomy_alg): NMPC Solver Root-Cause Diagnostic, Kinematic/Dynamic Feasibility,
CVaR-PPO Edge Cases & XAI Causal Faithfulness Verification."""
from __future__ import annotations

from collections import Counter
import json
import math
from pathlib import Path
import sys

import numpy as np
import torch

ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from taudrive.control import nmpc as m14
from taudrive.control import supervisor as m13
from taudrive.policy.ppo_cvar import CVaRLagrangianState, HybridPPOConfig, HybridRiskPolicy, ppo_cvar_loss
from workers.solver import AcadosNMPCBackend, casadi_nmpc_backend
from experiments.e8_control_benchmark import _make_reference, _plant_step, kinematic_mpc_backend


def diagnose_nmpc_failure_reasons() -> dict:
    """Measure exact per-step failure reasons (acados status vs M14 _hard/_rollout rejection!) on C01, C02, C03, C19."""
    acados_be = AcadosNMPCBackend(code_export_dir="/tmp/taudrive_diag_acados")
    low_grip = m14.Parameters(cf=31500.0, cr=33750.0)
    out = {}

    for sc_name, bname, bfn, p_plant in [
        ("C01_straight_10mps", "Dynamic_NMPC_acados", acados_be, m14.Parameters()),
        ("C01_straight_10mps", "Dynamic_NMPC_casadi", casadi_nmpc_backend, m14.Parameters()),
        ("C03_stop_and_go", "Dynamic_NMPC_casadi", casadi_nmpc_backend, m14.Parameters()),
        ("C19_low_grip_scurve", "Dynamic_NMPC_acados", acados_be, low_grip),
        ("C19_low_grip_scurve", "Kinematic_MPC", kinematic_mpc_backend, low_grip),
    ]:
        pts, state = _make_reference(sc_name if sc_name != "C19_low_grip_scurve" else "C02_scurve")
        ref = m13.AcceptedReference(
            accepted=True, reference_id=f"ref_{sc_name}",
            path=m13.Path(path_id=sc_name, samples=tuple((t, x, y, yaw) for t, x, y, yaw, _ in pts)),
            source="original", attempts=(), provenance=("diag", "val", "v1"),
        )
        ctrl = m14.Controller(backend=bfn, clock=lambda: 0)
        warm = None
        prev_u = m14.Input()
        reasons = Counter()
        statuses = Counter()
        warm_used = 0
        for step in range(45):
            t_ns = round(step * 0.1 * 1_000_000_000)
            lim = m14.Limits(
                decision_ns=t_ns, deadline_ns=t_ns + 500_000_000,
                run_id="diag", split="val", source_version="v1", episode="e",
                previous=prev_u, max_curvature=0.35, max_lateral_acceleration=8.0,
                tracking_radius=1.5, max_slack=4.0,
            )
            res = ctrl.solve(ref, state, lim, warm)
            reasons[res.reason] += 1
            statuses[res.status] += 1
            warm_used += int(res.warm_used)
            if res.eligible and res.command is not None:
                u = res.command
                warm = res.warm_start
            else:
                u = m14.Input(0.0, -2.0 if state.vx > 0.5 else 0.0)
                warm = None
            state = _plant_step(state, u, 0.1, p_plant)
            prev_u = u
        out[f"{sc_name}__{bname}"] = {
            "reasons": dict(reasons),
            "backend_statuses": {str(k): v for k, v in statuses.items()},
            "warm_used_steps": warm_used,
        }
    return out


def check_m14_20hz_warm_start_bug() -> dict:
    """Prove that M14 _continuous() rejects warm_start when control loop is 20 Hz (50 ms) with step_ns=100 ms."""
    pts, state = _make_reference("C01_straight_10mps")
    ref = m13.AcceptedReference(
        accepted=True, reference_id="ref_c01",
        path=m13.Path(path_id="c01", samples=tuple((t, x, y, yaw) for t, x, y, yaw, _ in pts)),
        source="original", attempts=(), provenance=("diag", "val", "v1"),
    )
    ctrl = m14.Controller(backend=m14.shooting_backend, clock=lambda: 0)
    lim0 = m14.Limits(decision_ns=0, deadline_ns=500_000_000, run_id="d", split="val", source_version="v1", episode="e", tracking_radius=1.5, max_slack=4.0)
    r0 = ctrl.solve(ref, state, lim0, None)
    lim_50ms = m14.Limits(decision_ns=50_000_000, deadline_ns=550_000_000, run_id="d", split="val", source_version="v1", episode="e", tracking_radius=1.5, max_slack=4.0)
    r_50ms = ctrl.solve(ref, state, lim_50ms, r0.warm_start)
    lim_100ms = m14.Limits(decision_ns=100_000_000, deadline_ns=600_000_000, run_id="d", split="val", source_version="v1", episode="e", tracking_radius=1.5, max_slack=4.0)
    r_100ms = ctrl.solve(ref, state, lim_100ms, r0.warm_start)
    return {
        "step0_warm_produced": r0.warm_start is not None,
        "at_50ms_20Hz_warm_used": r_50ms.warm_used,
        "at_100ms_10Hz_warm_used": r_100ms.warm_used,
    }


def check_m10_standstill_and_duplicate_route_bugs() -> dict:
    """Test M10 edge cases: duplicate route waypoints and tiny yaw noise at standstill."""
    from taudrive.planning import canonical as m09, features as m10
    from taudrive.planners import flow as m07

    times_s = tuple(round(0.1 * i, 1) for i in range(1, 51))
    # Standstill trajectory with tiny 1e-4 rad heading jitter (common in VLM/diffusion output)
    standstill_poses = tuple((0.0, 0.0, 1e-4 if i == 1 else 0.0) for i in range(1, 51))
    nt = m07.NativeTrajectory(seed=0, poses=standstill_poses, times_s=times_s)
    settings = m07.Settings(run_id="r", split="val", axes=("forward", "left"), heading_convention="ccw_rad")
    nts = m07.NativeTrajectorySet("f0", 0, (nt,), (0,), settings, "REASONING_PLANNING", {}, None, None, False, (), None, 0.0)
    pool = m09.canonicalize(m09.TimedNative(nts, 0.0, 0.0), 0.0, lambda _t: (0.0, 0.0, 0.0))
    scales = {k: (0.0, 1.0) for k in m10.UNITS}
    scene = m10.Scene(decision_ns=0, modes=(), run_id="r", split="val", source_version="v1")

    # Case A: standstill jitter
    feats = m10.score(pool, scene, m10.Constraints(route=((0.0, 0.0), (20.0, 0.0)), scales=scales))
    standstill_violations = feats.rows[0].violations

    # Case B: duplicate route waypoints
    dup_route_crashed = False
    try:
        m10.score(pool, scene, m10.Constraints(route=((0.0, 0.0), (0.0, 0.0), (20.0, 0.0)), scales=scales))
    except ValueError as exc:
        dup_route_crashed = str(exc)

    return {
        "standstill_tiny_yaw_jitter_violations": standstill_violations,
        "duplicate_route_waypoint_error": dup_route_crashed,
    }


def check_cvar_ppo_edge_cases() -> dict:
    """Test CVaR-PPO numerical edge cases: empty cost tensor, all-masked candidates, fp16 dtype mismatch."""
    res = {}
    # 1. Empty cost tensor in CVaRLagrangianState
    lag = CVaRLagrangianState(alpha=0.90, cost_limit_d=0.25)
    try:
        c = lag.cvar_estimate(torch.tensor([]))
        res["empty_cost_cvar_estimate"] = "NaN" if math.isnan(c) else c
    except Exception as exc:
        res["empty_cost_cvar_estimate"] = f"raised {type(exc).__name__}: {exc}"

    try:
        u = lag.update(torch.tensor([]))
        res["empty_cost_update_eta"] = "NaN" if math.isnan(u["eta"]) else u["eta"]
    except Exception as exc:
        res["empty_cost_update_eta"] = f"raised {type(exc).__name__}: {exc}"

    # 2. Extreme z saturation in squashed_gaussian_log_prob
    from taudrive.policy.ppo_cvar import squashed_gaussian_log_prob
    z_ext = torch.tensor([[50.0, -50.0, 100.0, -100.0, 0.0, 1e-7, 25.0, -25.0]])
    a, lj, lp = squashed_gaussian_log_prob(z_ext, torch.zeros_like(z_ext), torch.zeros_like(z_ext), torch.ones_like(z_ext))
    res["extreme_z_all_finite"] = bool(torch.isfinite(a).all() and torch.isfinite(lj).all() and torch.isfinite(lp).all())

    # 3. Half precision / bfloat16 hidden reset dtype mismatch
    cfg = HybridPPOConfig()
    pol = HybridRiskPolicy(cfg).to(dtype=torch.bfloat16)
    try:
        out = pol.act(
            torch.randn(2, 6, 10, dtype=torch.bfloat16),
            torch.ones(2, 6, dtype=torch.bool),
            torch.randn(2, 2, 6, dtype=torch.bfloat16),
            torch.randn(2, 2, dtype=torch.bfloat16),
            hidden=torch.zeros(1, 2, 64, dtype=torch.bfloat16),
            episode_start=torch.tensor([True, False]),
        )
        res["bf16_hidden_reset_ok"] = True
    except Exception as exc:
        res["bf16_hidden_reset_ok"] = f"FAILED: {type(exc).__name__}: {exc}"

    return res


def main() -> int:
    report = {
        "nmpc_failure_diagnosis": diagnose_nmpc_failure_reasons(),
        "m14_20hz_warm_start": check_m14_20hz_warm_start_bug(),
        "m10_edge_cases": check_m10_standstill_and_duplicate_route_bugs(),
        "cvar_ppo_edge_cases": check_cvar_ppo_edge_cases(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
