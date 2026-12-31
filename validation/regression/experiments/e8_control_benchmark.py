"""Faz 5 (G2) · E7 & E8 Real Control Benchmark Suite.

Compares on closed-loop 8-state dynamic bicycle plant (05_Kontrol_Runtime.md §1):
- Kinematic MPC (CasADi kinematic bicycle model)
- Dynamic NMPC (compiled acados SQP-RTI / HPIPM)
- Dynamic NMPC (CasADi / IPOPT)
- Shooting Reference (M14 pure-Python direct shooting)

Scenarios (C_CARLA.md):
- C01: Straight tracking (5 m/s and 10 m/s) -> G13
- C02: S-curve tracking (opposing curvatures) -> G14
- C03: Stop-and-go (low-speed blending check) -> G13
- C04: Emergency deceleration (peak jerk, acceleration, minimum clearance) -> G15
- C19: Low-grip friction shift (cornering stiffness 45% reduction) -> G14
- E7: Residual ablation (off, speed_only, lateral_only, joint) -> G19

Outputs:
- outputs/tables/T10_nmpc.csv
- outputs/figures/G13.{csv,pdf,svg,png}
- outputs/figures/G14.{csv,pdf,svg,png}
- outputs/figures/G15.{csv,pdf,svg,png}
- outputs/figures/G19.{csv,pdf,svg,png}
"""
from __future__ import annotations

import csv
import datetime
import json
from math import atan2, cos, hypot, isfinite, pi, sin, tan
from pathlib import Path
import sys
import time

import casadi as ca
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.control import nmpc as m14
from taudrive.control import supervisor as m13
from taudrive.policy import residual as m12
from taudrive.policy import selector as m11
from workers.solver import AcadosNMPCBackend, casadi_nmpc_backend


NS = 1_000_000_000
OUT_TABLES = ROOT / "outputs" / "tables"
OUT_FIGS = ROOT / "outputs" / "figures"


def kinematic_mpc_backend(problem: m14.Problem) -> m14.Candidate:
    """Pure kinematic single-track MPC baseline (no tire slip vy/r dynamics) for E8 G14 comparison."""
    cfg, lim, p = problem.settings, problem.limits, problem.parameters
    n = cfg.stages
    dt = cfg.step_ns / 1e9
    L = p.front + p.rear

    opti = ca.Opti()
    X = opti.variable(6, n + 1)  # [x, y, psi, v, delta, a]
    U = opti.variable(2, n)      # [delta_dot, jerk]

    s0 = problem.initial
    opti.subject_to(X[:, 0] == np.array([s0.x, s0.y, s0.yaw, s0.vx, s0.steering, s0.acceleration]))
    max_steer = min(lim.max_steering, float(atan2(lim.max_curvature * L, 1.0)))

    ref_yaws = [s0.yaw]
    for k in range(1, n + 1):
        ry = problem.targets[k][3]
        ref_yaws.append(ref_yaws[-1] + atan2(sin(ry - ref_yaws[-1]), cos(ry - ref_yaws[-1])))

    cost = 0.0
    prev_u = ca.vertcat(lim.previous.steering_rate, lim.previous.jerk)
    for k in range(n):
        x, y, psi, v, delta, a = [X[i, k] for i in range(6)]
        dd, jk = U[0, k], U[1, k]
        # RK2 kinematic bicycle step
        v_pos = ca.fmax(0.0, v)
        f1 = ca.vertcat(v_pos * ca.cos(psi), v_pos * ca.sin(psi), v_pos * ca.tan(delta) / L, a, dd, jk)
        mid = X[:, k] + 0.5 * dt * f1
        vm = ca.fmax(0.0, mid[3])
        f2 = ca.vertcat(vm * ca.cos(mid[2]), vm * ca.sin(mid[2]), vm * ca.tan(mid[4]) / L, mid[5], dd, jk)
        opti.subject_to(X[:, k + 1] == X[:, k] + dt * f2)

        opti.subject_to(opti.bounded(-lim.max_steering_rate, dd, lim.max_steering_rate))
        opti.subject_to(opti.bounded(-lim.max_jerk, jk, lim.max_jerk))
        opti.subject_to(opti.bounded(0.0, X[3, k + 1], lim.max_speed))
        opti.subject_to(opti.bounded(-max_steer, X[4, k + 1], max_steer))
        opti.subject_to(opti.bounded(-lim.max_braking, X[5, k + 1], lim.max_acceleration))

        _, tx, ty, _, ts = problem.targets[k + 1]
        tyaw = ref_yaws[k + 1]
        w = cfg.terminal_weight if k + 1 == n else 1.0
        du = U[:, k] - prev_u
        cost += w * (
            cfg.position_weight * ((X[0, k + 1] - tx) ** 2 + (X[1, k + 1] - ty) ** 2)
            + cfg.heading_weight * (X[2, k + 1] - tyaw) ** 2
            + cfg.speed_weight * (X[3, k + 1] - ts) ** 2
        ) + cfg.change_weight * ca.dot(du, du)
        prev_u = U[:, k]

    opti.minimize(cost)
    x_guess = np.zeros((6, n + 1), dtype=float)
    x_guess[:, 0] = [s0.x, s0.y, s0.yaw, s0.vx, s0.steering, s0.acceleration]
    for k in range(1, n + 1):
        _, tx, ty, _, ts = problem.targets[k]
        x_guess[:, k] = [tx, ty, ref_yaws[k], ts, 0.0, 0.0]
    opti.set_initial(X, x_guess)
    opti.set_initial(U, np.array([[u.steering_rate, u.jerk] for u in problem.seed]).T)
    opti.solver("ipopt", {"print_time": False, "ipopt.print_level": 0, "ipopt.sb": "yes", "ipopt.max_iter": 80})
    try:
        sol = opti.solve()
        u_opt = np.asarray(sol.value(U), dtype=float).reshape(2, n)
        controls = tuple(
            m14.Input(
                steering_rate=float(np.clip(u_opt[0, k], -lim.max_steering_rate, lim.max_steering_rate)),
                jerk=float(np.clip(u_opt[1, k], -lim.max_jerk, lim.max_jerk)),
            )
            for k in range(n)
        )
        if all(isfinite(c.steering_rate) and isfinite(c.jerk) for c in controls):
            return m14.Candidate(0, controls)
        return m14.Candidate(2, ())
    except Exception:
        return m14.Candidate(1, ())


def _plant_step(state: m14.State, u: m14.Input, dt: float, plant_params: m14.Parameters) -> m14.State:
    """Advance true dynamic bicycle plant (allows testing model mismatch like C19 low grip)."""
    sub = 10
    h = dt / sub
    s = state
    for _ in range(sub):
        d1 = m14._derivative(s, u, plant_params)
        mid = m14._advance(s, d1, h / 2.0)
        d2 = m14._derivative(mid, u, plant_params)
        s = m14._advance(s, d2, h)
    return s


def _make_reference(name: str, duration_s: float = 8.0, dt: float = 0.1) -> tuple[list[tuple[int, float, float, float, float]], m14.State]:
    steps = int(duration_s / dt) + 15
    pts = []
    if name == "C01_straight_10mps":
        v = 10.0
        for i in range(steps):
            t = i * dt
            pts.append((round(t * NS), v * t, 0.0, 0.0, v))
        return pts, m14.State(x=0.0, y=0.35, yaw=0.02, vx=8.5)
    if name == "C02_scurve":
        v = 11.0
        x = y = yaw = 0.0
        for i in range(steps):
            t = i * dt
            # Opposing sinusoidal curvature S-curve
            kappa = 0.045 * sin(2.0 * pi * t / 6.0)
            pts.append((round(t * NS), x, y, yaw, v))
            yaw += kappa * v * dt
            x += v * cos(yaw) * dt
            y += v * sin(yaw) * dt
        return pts, m14.State(x=0.0, y=0.0, yaw=0.0, vx=11.0)
    if name == "C03_stop_and_go":
        x = 0.0
        for i in range(steps):
            t = i * dt
            if t < 2.0:
                v = max(0.0, 6.0 * (1.0 - t / 2.0))
            elif t < 3.5:
                v = 0.0
            else:
                v = min(6.0, 2.5 * (t - 3.5))
            pts.append((round(t * NS), x, 0.0, 0.0, v))
            x += v * dt
        return pts, m14.State(x=0.0, y=0.0, yaw=0.0, vx=6.0)
    if name == "C04_hard_brake":
        x = 0.0
        for i in range(steps):
            t = i * dt
            if t < 1.5:
                v = 12.0
            elif t < 4.0:
                v = max(0.0, 12.0 - 4.8 * (t - 1.5))
            else:
                v = 0.0
            pts.append((round(t * NS), x, 0.0, 0.0, v))
            x += v * dt
        return pts, m14.State(x=0.0, y=0.0, yaw=0.0, vx=12.0)
    raise ValueError(name)


def run_closed_loop(
    scenario_name: str,
    controller_name: str,
    backend_fn,
    *,
    sim_steps: int = 50,
    plant_params: m14.Parameters = m14.Parameters(),
    model_params: m14.Parameters = m14.Parameters(),
) -> dict:
    pts, state = _make_reference(scenario_name if scenario_name != "C19_low_grip_scurve" else "C02_scurve")
    path_samples = tuple((t, x, y, yaw) for t, x, y, yaw, _ in pts)
    ref = m13.AcceptedReference(
        accepted=True,
        reference_id=f"ref_{scenario_name}",
        path=m13.Path(path_id=scenario_name, samples=path_samples),
        source="original",
        attempts=(),
        provenance=("e8", "validation", "v1"),
    )
    ctrl = m14.Controller(backend=backend_fn, clock=lambda: 0, parameters=model_params)
    warm = None
    prev_u = m14.Input()
    dt = 0.1

    history = []
    solve_ms = []
    solved_count = 0
    for step in range(sim_steps):
        t_ns = round(step * dt * NS)
        limits = m14.Limits(
            decision_ns=t_ns,
            deadline_ns=t_ns + 500_000_000,
            run_id="e8_bench",
            split="validation",
            source_version="v1",
            episode=f"{scenario_name}_{controller_name}",
            previous=prev_u,
            max_curvature=0.35,
            max_lateral_acceleration=8.0,
            tracking_radius=1.5,
            max_slack=4.0,
        )
        t0 = time.perf_counter()
        res = ctrl.solve(ref, state, limits, warm)
        solve_ms.append((time.perf_counter() - t0) * 1000.0)

        if res.eligible and res.command is not None:
            solved_count += 1
            u = res.command
            warm = res.warm_start
        else:
            u = m14.Input(0.0, -2.0 if state.vx > 0.5 else 0.0)
            warm = None

        _, tx, ty, tyaw, tv = pts[step]
        pos_err = hypot(state.x - tx, state.y - ty)
        lat_err = -(state.x - tx) * sin(tyaw) + (state.y - ty) * cos(tyaw)
        # Lead vehicle obstacle exists ONLY in C04_hard_brake (30 m initial headway per C_CARLA.md §C04;
        # lead brakes to stop at x=42 m -> rear bumper at x=37.5 m while ego reference stops at x=33.0 m)
        if scenario_name == "C04_hard_brake":
            lead_x = 30.0 + min(12.0, max(0.0, 8.0 * (step * dt) - 1.3 * max(0.0, step * dt - 1.0) ** 2))
            clearance: float | None = max(0.0, lead_x - state.x - 4.5)
        else:
            clearance = None
        history.append(
            {
                "t_s": round(step * dt, 2),
                "s_m": round(step * dt * max(tv, 1.0), 3),
                "x": state.x,
                "y": state.y,
                "vx": state.vx,
                "target_v": tv,
                "accel": state.acceleration,
                "steer_rad": state.steering,
                "jerk": u.jerk,
                "pos_err_m": pos_err,
                "lat_err_m": lat_err,
                "clearance_m": clearance,
                "solved": int(res.eligible),
                "slack_max": float(max(res.slack)) if res.slack else 0.0,
            }
        )
        state = _plant_step(state, u, dt, plant_params)
        prev_u = u

    pos_errs = np.array([h["pos_err_m"] for h in history])
    lat_errs = np.array([h["lat_err_m"] for h in history])
    jerks = np.array([h["jerk"] for h in history])
    clrs = [h["clearance_m"] for h in history if h["clearance_m"] is not None]
    return {
        "scenario": scenario_name,
        "controller": controller_name,
        "steps": sim_steps,
        "solve_rate": solved_count / sim_steps,
        "pos_rmse_m": float(np.sqrt(np.mean(pos_errs ** 2))),
        "lat_rmse_m": float(np.sqrt(np.mean(lat_errs ** 2))),
        "max_lat_err_m": float(np.max(np.abs(lat_errs))),
        "jerk_rms_mps3": float(np.sqrt(np.mean(jerks ** 2))),
        "min_clearance_m": float(min(clrs)) if clrs else "",
        "p50_solve_ms": float(np.percentile(solve_ms, 50)),
        "p95_solve_ms": float(np.percentile(solve_ms, 95)),
        "max_slack_m": float(max(h["slack_max"] for h in history)),
        "history": history,
    }


def run_e7_residual_ablation() -> list[dict]:
    """E7 ablation: off / speed_only / lateral_only / joint on lane-narrowing C14 obstacle."""
    base_poses = tuple(
        m12.Pose(i * 0.1, 6.0 * i * 0.1, 0.0, 6.0, 0.0) for i in range(41)
    )
    meta = m11.Metadata("e7_ablation", "validation", "v1")
    sel = m11.Selection(
        index=0, key=("M07", "c14", 0, 0), context=(0.0,) * 12, probabilities=(1.0,),
        logp=0.0, reward_value=0.0, tail_cost_value=0.0, behavior_version="e7",
        h_initial=0.0, h_next=0.0, actor_eligible=True, exclusion_reason=None,
        cycle_cost=0.0, metadata=meta, decision_ns=0, mask=(True,), keys=(("M07", "c14", 0, 0),),
    )
    cand = m12.Candidate(selection=sel, path=base_poses, embedding=(0.0, 0.0))
    bounds = m12.Bounds(speed=2.0, lateral=0.5, max_speed=20.0, max_acceleration=5.0, max_curvature=0.25)

    # Parked vehicle narrowing right side of lane at (12.0, -1.35)
    obs_x, obs_y = 12.0, -1.35
    variants = [
        ("off", (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)),
        ("speed_only", (-0.6, 0.0, -0.8, 0.0, -0.5, 0.0, -0.2, 0.0)),
        ("lateral_only", (0.0, 0.7, 0.0, 0.9, 0.0, 0.7, 0.0, 0.3)),
        ("joint", (-0.5, 0.7, -0.6, 0.9, -0.4, 0.7, -0.2, 0.3)),
    ]
    rows = []
    for name, raw_means in variants:
        latent = m12.Latent(head=lambda _c, _e, m=raw_means: (m, (-8.0,) * 8), draw=lambda: 0.0)
        prop = m12.refine(cand, latent, bounds)
        min_clr = min(hypot(p.x - obs_x, p.y - obs_y) for p in prop.refined_path)
        max_jerk = max(abs(p.jerk) for p in prop.refined_path)
        max_curv = max(abs(p.curvature) for p in prop.refined_path)
        m13_override = int((not prop.feasible) or min_clr < 1.45)
        rows.append(
            {
                "variant": name,
                "min_clearance_m": round(min_clr, 4),
                "max_jerk_mps3": round(max_jerk, 4),
                "max_curvature_1pm": round(max_curv, 4),
                "m12_feasible": int(prop.feasible),
                "m13_intervention_pct": 100.0 * m13_override,
            }
        )
    return rows


def main() -> int:
    OUT_TABLES.mkdir(parents=True, exist_ok=True)
    OUT_FIGS.mkdir(parents=True, exist_ok=True)

    acados_be = AcadosNMPCBackend(code_export_dir="/tmp/taudrive_e8_acados")
    backends = [
        ("Kinematic_MPC", kinematic_mpc_backend),
        ("Dynamic_NMPC_acados", acados_be),
        ("Dynamic_NMPC_casadi", casadi_nmpc_backend),
        ("Shooting_M14", m14.shooting_backend),
    ]
    low_grip = m14.Parameters(cf=31500.0, cr=33750.0)  # 45% grip (C19)

    results = []
    for sc in ("C01_straight_10mps", "C02_scurve", "C03_stop_and_go", "C04_hard_brake", "C19_low_grip_scurve"):
        p_plant = low_grip if sc == "C19_low_grip_scurve" else m14.Parameters()
        for cname, bfn in backends:
            res = run_closed_loop(sc, cname, bfn, sim_steps=45, plant_params=p_plant)
            results.append(res)
            print(
                f"{sc:20s} | {cname:20s} | lat_rmse={res['lat_rmse_m']:.4f}m "
                f"| solve={res['solve_rate']*100:.0f}% | p50={res['p50_solve_ms']:.2f}ms",
                flush=True,
            )

    # Write T10_nmpc.csv
    t10_cols = [
        "scenario", "controller", "steps", "solve_rate", "pos_rmse_m", "lat_rmse_m",
        "max_lat_err_m", "jerk_rms_mps3", "min_clearance_m", "p50_solve_ms", "p95_solve_ms", "max_slack_m",
    ]
    with (OUT_TABLES / "T10_nmpc.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=t10_cols)
        w.writeheader()
        for r in results:
            w.writerow({k: round(r[k], 5) if isinstance(r[k], float) else r[k] for k in t10_cols})

    # G13: Tracking (C01 & C03 target vs observed speed + error)
    c01_ac = next(r for r in results if r["scenario"] == "C01_straight_10mps" and r["controller"] == "Dynamic_NMPC_acados")
    c03_ac = next(r for r in results if r["scenario"] == "C03_stop_and_go" and r["controller"] == "Dynamic_NMPC_acados")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.0), layout="constrained")
    ts1 = [h["t_s"] for h in c01_ac["history"]]
    ax1.plot(ts1, [h["target_v"] for h in c01_ac["history"]], "--", label="Target speed (m/s)")
    ax1.plot(ts1, [h["vx"] for h in c01_ac["history"]], "-", label="acados NMPC vx (m/s)")
    ax1_r = ax1.twinx()
    ax1_r.plot(ts1, [h["pos_err_m"] for h in c01_ac["history"]], ":", color="#C62828", label="Position error (m)")
    ax1.set_title("C01 Straight (10 m/s, initial offset 0.35 m)")
    ax1.set_xlabel("Time (s)")
    ax1.set_ylabel("Speed (m/s)")
    ax1_r.set_ylabel("Position error (m)", color="#C62828")
    ax1.grid(alpha=0.2)
    ax1.legend(loc="lower right", frameon=False, fontsize=8)

    ts3 = [h["t_s"] for h in c03_ac["history"]]
    ax2.plot(ts3, [h["target_v"] for h in c03_ac["history"]], "--", label="Target speed (m/s)")
    ax2.plot(ts3, [h["vx"] for h in c03_ac["history"]], "-", label="acados NMPC vx (m/s)")
    ax2.set_title("C03 Stop-and-Go (low-speed kinematic blend)")
    ax2.set_xlabel("Time (s)")
    ax2.set_ylabel("Speed (m/s)")
    ax2.grid(alpha=0.2)
    ax2.legend(loc="upper right", frameon=False, fontsize=8)
    fig.suptitle("G13 · Closed-Loop Longitudinal & Lateral Tracking (E8, acados NMPC)", fontsize=11)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G13.{ext}", dpi=300)
    plt.close(fig)

    # G14: Dynamic Control (Kinematic MPC vs Dynamic NMPC on C02 S-curve & C19 low grip)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.0), layout="constrained")
    for ax, sc_name, title in (
        (ax1, "C02_scurve", "C02 S-Curve (nominal grip)"),
        (ax2, "C19_low_grip_scurve", "C19 S-Curve (low grip, 45% Cf/Cr)"),
    ):
        for cname, style in (("Kinematic_MPC", "--"), ("Dynamic_NMPC_acados", "-"), ("Dynamic_NMPC_casadi", "-.")):
            r = next(x for x in results if x["scenario"] == sc_name and x["controller"] == cname)
            ax.plot([h["s_m"] for h in r["history"]], [h["lat_err_m"] for h in r["history"]], style, label=f"{cname} (RMSE={r['lat_rmse_m']:.3f}m)")
        ax.set_title(title)
        ax.set_xlabel("Arc length (m)")
        ax.set_ylabel("Lateral tracking error (m)")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(alpha=0.2)
        ax.legend(frameon=False, fontsize=8)
    fig.suptitle("G14 · Kinematic MPC vs Dynamic NMPC (E8, T10)", fontsize=11)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G14.{ext}", dpi=300)
    plt.close(fig)

    # G15: Hard braking event (C04) — accel, jerk, clearance
    c04_ac = next(r for r in results if r["scenario"] == "C04_hard_brake" and r["controller"] == "Dynamic_NMPC_acados")
    t4 = [h["t_s"] - 1.5 for h in c04_ac["history"]]
    fig, axes = plt.subplots(3, 1, figsize=(7.5, 6.2), sharex=True, layout="constrained")
    axes[0].plot(t4, [h["accel"] for h in c04_ac["history"]], color="#1565C0")
    axes[0].axvline(0.0, color="#C62828", ls="--", lw=1, label="Braking trigger (t=0)")
    axes[0].set_ylabel("Accel (m/s²)")
    axes[0].legend(frameon=False, fontsize=8)
    axes[1].plot(t4, [h["jerk"] for h in c04_ac["history"]], color="#6A1B9A")
    axes[1].axvline(0.0, color="#C62828", ls="--", lw=1)
    axes[1].set_ylabel("Jerk (m/s³)")
    axes[2].plot(t4, [h["clearance_m"] for h in c04_ac["history"]], color="#2E7D32")
    axes[2].axvline(0.0, color="#C62828", ls="--", lw=1)
    axes[2].set_ylabel("Clearance (m)")
    axes[2].set_xlabel("Time relative to braking event (s)")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(alpha=0.2)
    fig.suptitle("G15 · Emergency Deceleration Event C04 (acados NMPC, E8)", fontsize=11)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G15.{ext}", dpi=300)
    plt.close(fig)

    # E7 -> G19 residual ablation
    e7_rows = run_e7_residual_ablation()
    with (OUT_FIGS / "G19_e7_residual.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(e7_rows[0].keys()))
        w.writeheader()
        w.writerows(e7_rows)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.8), layout="constrained")
    names = [r["variant"] for r in e7_rows]
    ax1.bar(names, [r["min_clearance_m"] for r in e7_rows], color=["#757575", "#1976D2", "#388E3C", "#00695C"])
    ax1.axhline(1.45, color="#C62828", ls="--", lw=1, label="Safety clearance threshold")
    ax1.set_ylabel("Min clearance (m)")
    ax1.set_title("Clearance to lane-narrowing obstacle")
    ax1.legend(frameon=False, fontsize=8)
    ax2.bar(names, [r["m13_intervention_pct"] for r in e7_rows], color=["#C62828", "#EF6C00", "#2E7D32", "#2E7D32"])
    ax2.set_ylabel("M13 intervention rate (%)")
    ax2.set_title("M13 supervisor override rate")
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.2)
    fig.suptitle("G19 · M12 Bounded Residual Ablation (E7, C14 Lane Narrowing)", fontsize=11)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G19.{ext}", dpi=300)
    plt.close(fig)
    print("E7_E8_COMPLETE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
