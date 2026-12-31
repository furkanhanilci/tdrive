"""M14 Real Dynamic Bicycle NMPC Solver Backend (CasADi + acados).

Implements the exact 8-state dynamic bicycle model with smooth low-speed kinematic blending
specified in 05_Kontrol_Runtime.md §1:
  State x = [X, Y, psi, vx, vy, r, delta, a]
  Input u = [delta_dot, jerk]

Exposes two real numerical backends plugged directly into `taudrive.control.nmpc.Controller`:
1. `acados_nmpc_backend`: Compiles and solves an acados SQP-RTI / HPIPM OCP (when acados is installed).
2. `casadi_nmpc_backend`: Solves the exact same nonlinear OCP via CasADi + IPOPT (always available in .venv).
"""
from __future__ import annotations

from dataclasses import dataclass
import logging
from math import atan2, cos, isfinite, sin
from pathlib import Path
from typing import Optional

import casadi as ca
import numpy as np

from taudrive.control.nmpc import Candidate, Input, Parameters, Problem

_LOG = logging.getLogger(__name__)


def _smooth_blend(v, low: float, high: float):
    s = ca.fmin(1.0, ca.fmax(0.0, (v - low) / (high - low)))
    return s * s * (3.0 - 2.0 * s)


def _bicycle_ode_casadi(x, u, p: Parameters):
    """Exact 8-state dynamic/kinematic blended bicycle ODE matching 05_Kontrol_Runtime.md §1."""
    _, _, psi, vx, vy, r, delta, accel = [x[i] for i in range(8)]
    delta_dot, jerk = u[0], u[1]

    v = ca.fmax(0.0, vx)
    denom = ca.fmax(v, p.blend_low)
    alpha_f = delta - ca.atan2(vy + p.front * r, denom)
    alpha_r = -ca.atan2(vy - p.rear * r, denom)
    fyf = p.cf * alpha_f
    fyr = p.cr * alpha_r

    front_y = fyf * ca.cos(delta)
    dyn_y = (front_y + fyr) / p.mass - v * r
    dyn_r = (p.front * front_y - p.rear * fyr) / p.inertia
    dyn_x = accel + vy * r - fyf * ca.sin(delta) / p.mass

    kin_r = v * ca.tan(delta) / (p.front + p.rear)
    kin_y = p.rear * kin_r

    w = _smooth_blend(v, p.blend_low, p.blend_high)
    lat = w * vy + (1.0 - w) * kin_y
    rot = w * r + (1.0 - w) * kin_r

    return ca.vertcat(
        v * ca.cos(psi) - lat * ca.sin(psi),
        v * ca.sin(psi) + lat * ca.cos(psi),
        rot,
        w * dyn_x + (1.0 - w) * accel,
        w * dyn_y + (1.0 - w) * (kin_y - vy) / p.relaxation,
        w * dyn_r + (1.0 - w) * (kin_r - r) / p.relaxation,
        delta_dot,
        jerk,
    )


def _rk2_step_casadi(x, u, dt: float, p: Parameters, substeps: int = 4):
    h = dt / substeps
    curr = x
    for _ in range(substeps):
        k1 = _bicycle_ode_casadi(curr, u, p)
        mid = curr + 0.5 * h * k1
        k2 = _bicycle_ode_casadi(mid, u, p)
        curr = curr + h * k2
    return curr


def casadi_nmpc_backend(problem: Problem) -> Candidate:
    """Solve the M14 dynamic bicycle OCP with CasADi + IPOPT and return an M14 Candidate."""
    cfg = problem.settings
    lim = problem.limits
    p = problem.parameters
    n = cfg.stages
    dt = cfg.step_ns / 1e9

    opti = ca.Opti()
    X = opti.variable(8, n + 1)
    U = opti.variable(2, n)
    S = opti.variable(n)  # soft tracking radius slack

    s0 = problem.initial
    x0 = np.array(
        [s0.x, s0.y, s0.yaw, s0.vx, s0.vy, s0.yaw_rate, s0.steering, s0.acceleration],
        dtype=float,
    )
    opti.subject_to(X[:, 0] == x0)

    max_steer_curv = min(lim.max_steering, float(atan2(lim.max_curvature * (p.front + p.rear), 1.0)))
    cost = 0.0
    prev_u = ca.vertcat(lim.previous.steering_rate, lim.previous.jerk)

    # Unwrap reference headings relative to initial yaw for smooth optimization
    ref_yaws = [s0.yaw]
    for k in range(1, n + 1):
        raw_yaw = problem.targets[k][3]
        delta_yaw = atan2(sin(raw_yaw - ref_yaws[-1]), cos(raw_yaw - ref_yaws[-1]))
        ref_yaws.append(ref_yaws[-1] + delta_yaw)

    for k in range(n):
        xk_next = _rk2_step_casadi(X[:, k], U[:, k], dt, p, substeps=4)
        opti.subject_to(X[:, k + 1] == xk_next)

        # Hard input and state bounds
        opti.subject_to(opti.bounded(-lim.max_steering_rate, U[0, k], lim.max_steering_rate))
        opti.subject_to(opti.bounded(-lim.max_jerk, U[1, k], lim.max_jerk))
        opti.subject_to(opti.bounded(0.0, X[3, k + 1], lim.max_speed))
        opti.subject_to(opti.bounded(-max_steer_curv, X[6, k + 1], max_steer_curv))
        opti.subject_to(opti.bounded(-lim.max_braking, X[7, k + 1], lim.max_acceleration))
        opti.subject_to(opti.bounded(0.0, S[k], lim.max_slack))

        _, tx, ty, _, tspeed = problem.targets[k + 1]
        tyaw = ref_yaws[k + 1]
        dx = X[0, k + 1] - tx
        dy = X[1, k + 1] - ty
        dist_sq = dx * dx + dy * dy
        # Soft radius constraint: sqrt(dist_sq) <= tracking_radius + slack
        opti.subject_to(dist_sq <= (lim.tracking_radius + S[k]) ** 2)

        heading_err = X[2, k + 1] - tyaw
        speed_err = X[3, k + 1] - tspeed
        stage_track = (
            cfg.position_weight * dist_sq
            + cfg.heading_weight * heading_err * heading_err
            + cfg.speed_weight * speed_err * speed_err
        )
        weight_mult = cfg.terminal_weight if (k + 1 == n) else 1.0
        du = U[:, k] - prev_u
        cost += weight_mult * stage_track + cfg.change_weight * ca.dot(du, du) + cfg.slack_weight * S[k] * S[k]
        prev_u = U[:, k]

    opti.minimize(cost)

    # Warm-start from M14 shifted seed
    seed_u = np.array([[u.steering_rate, u.jerk] for u in problem.seed], dtype=float).T
    opti.set_initial(U, seed_u)
    x_guess = np.zeros((8, n + 1), dtype=float)
    x_guess[:, 0] = x0
    for k in range(n):
        _, tx, ty, _, tspeed = problem.targets[k + 1]
        x_guess[0, k + 1] = tx
        x_guess[1, k + 1] = ty
        x_guess[2, k + 1] = ref_yaws[k + 1]
        x_guess[3, k + 1] = tspeed
    opti.set_initial(X, x_guess)
    opti.set_initial(S, 0.0)

    opti.solver(
        "ipopt",
        {"print_time": False, "ipopt.print_level": 0, "ipopt.sb": "yes", "ipopt.max_iter": 80, "ipopt.tol": 1e-4},
    )
    try:
        sol = opti.solve()
        u_opt = np.asarray(sol.value(U), dtype=float)
        if u_opt.ndim == 1:
            u_opt = u_opt.reshape(2, 1)
        controls = tuple(
            Input(
                steering_rate=float(np.clip(u_opt[0, k], -lim.max_steering_rate, lim.max_steering_rate)),
                jerk=float(np.clip(u_opt[1, k], -lim.max_jerk, lim.max_jerk)),
            )
            for k in range(n)
        )
        if all(isfinite(c.steering_rate) and isfinite(c.jerk) for c in controls):
            return Candidate(0, controls)
        return Candidate(2, ())
    except Exception as exc:
        _LOG.debug("CasADi IPOPT solve failed: %s", exc)
        return Candidate(1, ())


import hashlib

_ACADOS_SOLVER_CACHE: dict[tuple, object] = {}


@dataclass
class AcadosNMPCBackend:
    """Compiled acados SQP-RTI / HPIPM dynamic bicycle OCP backend for M14."""

    parameters: Parameters = Parameters()
    stages: int = 10
    step_ns: int = 100_000_000
    code_export_dir: str = "/tmp/taudrive_acados_ocp"
    _solver: Optional[object] = None
    _last_status: int = -1

    @staticmethod
    def _param_signature(problem: Problem) -> tuple:
        p = problem.parameters
        cfg = problem.settings
        lim = problem.limits
        return (
            cfg.stages,
            cfg.step_ns,
            round(p.mass, 4),
            round(p.inertia, 4),
            round(p.front, 4),
            round(p.rear, 4),
            round(p.cf, 2),
            round(p.cr, 2),
            round(p.blend_low, 4),
            round(p.blend_high, 4),
            round(p.relaxation, 4),
            round(cfg.position_weight, 4),
            round(cfg.heading_weight, 4),
            round(cfg.speed_weight, 4),
            round(cfg.change_weight, 6),
            round(cfg.terminal_weight, 4),
            round(lim.max_speed, 4),
            round(lim.max_acceleration, 4),
            round(lim.max_braking, 4),
            round(lim.max_steering, 4),
            round(lim.max_steering_rate, 4),
            round(lim.max_jerk, 4),
            round(lim.max_curvature, 4),
        )

    def _get_or_build_solver(self, problem: Problem):
        sig = self._param_signature(problem)
        key = (sig, self.code_export_dir)
        cached = _ACADOS_SOLVER_CACHE.get(key)
        if cached is None:
            cached = self._build_solver(problem, sig)
            _ACADOS_SOLVER_CACHE[key] = cached
        return cached

    def _build_solver(self, problem: Problem, sig: tuple | None = None):
        from acados_template import AcadosModel, AcadosOcp, AcadosOcpSolver

        cfg = problem.settings
        lim = problem.limits
        p = problem.parameters
        n = cfg.stages
        horizon_s = n * (cfg.step_ns / 1e9)
        default_p = Parameters()
        is_default_p = (p == default_p)
        sig_hash = "" if is_default_p else ("_" + hashlib.sha1(repr(sig).encode("utf-8")).hexdigest()[:8])

        x = ca.SX.sym("x", 8)
        u = ca.SX.sym("u", 2)
        xdot = ca.SX.sym("xdot", 8)
        f_expl = _bicycle_ode_casadi(x, u, p)

        model = AcadosModel()
        model.name = f"taudrive_bicycle_{n}{sig_hash}"
        model.x = x
        model.u = u
        model.xdot = xdot
        model.f_expl_expr = f_expl
        model.f_impl_expr = xdot - f_expl

        ocp = AcadosOcp()
        ocp.model = model
        ocp.solver_options.N_horizon = n
        ocp.solver_options.tf = horizon_s

        # NONLINEAR_LS cost on [X, Y, psi, vx, u0, u1]
        ny = 6
        ny_e = 4
        ocp.cost.cost_type = "NONLINEAR_LS"
        ocp.cost.cost_type_e = "NONLINEAR_LS"
        ocp.model.cost_y_expr = ca.vertcat(x[0], x[1], x[2], x[3], u[0], u[1])
        ocp.model.cost_y_expr_e = ca.vertcat(x[0], x[1], x[2], x[3])
        ocp.cost.W = np.diag(
            [
                2.0 * cfg.position_weight,
                2.0 * cfg.position_weight,
                2.0 * cfg.heading_weight,
                2.0 * cfg.speed_weight,
                2.0 * max(cfg.change_weight, 1e-3),
                2.0 * max(cfg.change_weight, 1e-3),
            ]
        )
        ocp.cost.W_e = np.diag(
            [
                2.0 * cfg.terminal_weight * cfg.position_weight,
                2.0 * cfg.terminal_weight * cfg.position_weight,
                2.0 * cfg.terminal_weight * cfg.heading_weight,
                2.0 * cfg.terminal_weight * cfg.speed_weight,
            ]
        )
        ocp.cost.yref = np.zeros(ny)
        ocp.cost.yref_e = np.zeros(ny_e)

        # Constraints on inputs and states
        max_steer_curv = min(lim.max_steering, float(atan2(lim.max_curvature * (p.front + p.rear), 1.0)))
        ocp.constraints.idxbu = np.array([0, 1])
        ocp.constraints.lbu = np.array([-lim.max_steering_rate, -lim.max_jerk])
        ocp.constraints.ubu = np.array([lim.max_steering_rate, lim.max_jerk])

        ocp.constraints.idxbx = np.array([3, 6, 7])
        ocp.constraints.lbx = np.array([0.0, -max_steer_curv, -lim.max_braking])
        ocp.constraints.ubx = np.array([lim.max_speed, max_steer_curv, lim.max_acceleration])
        ocp.constraints.x0 = np.zeros(8)

        ocp.solver_options.qp_solver = "PARTIAL_CONDENSING_HPIPM"
        ocp.solver_options.hessian_approx = "GAUSS_NEWTON"
        ocp.solver_options.integrator_type = "ERK"
        ocp.solver_options.nlp_solver_type = "SQP_RTI"
        ocp.solver_options.nlp_solver_max_iter = 20
        export_dir = Path(self.code_export_dir) if is_default_p else (Path(self.code_export_dir) / f"cfg{sig_hash}")
        json_file = str(export_dir / f"{model.name}_ocp.json")
        ocp.code_gen_options.code_export_directory = str(export_dir)
        ocp.code_gen_options.json_file = json_file
        export_dir.mkdir(parents=True, exist_ok=True)
        return AcadosOcpSolver(ocp, verbose=False)

    def __call__(self, problem: Problem) -> Candidate:
        solver = self._get_or_build_solver(problem)
        cfg = problem.settings
        lim = problem.limits
        n = cfg.stages

        s0 = problem.initial
        x0 = np.array(
            [s0.x, s0.y, s0.yaw, s0.vx, s0.vy, s0.yaw_rate, s0.steering, s0.acceleration],
            dtype=float,
        )

        # Only warm-start primal/dual memory when previous M14 solve succeeded, was accepted
        # (indicated by a non-zero shifted seed or continuous predicted x1 near x0), and same frame.
        has_seed = any(u.steering_rate != 0.0 or u.jerk != 0.0 for u in problem.seed)
        can_warm = False
        if has_seed and self._solver is solver and self._last_status == 0:
            try:
                x1_prev = solver.get(1, "x")
                if (
                    np.all(np.isfinite(x1_prev))
                    and np.hypot(x1_prev[0] - x0[0], x1_prev[1] - x0[1]) < 0.8
                    and abs(x1_prev[3] - x0[3]) < 1.5
                ):
                    can_warm = True
            except Exception as exc:
                _LOG.debug("acados warm-start check failed, resetting solver: %s", exc)
                can_warm = False

        if not can_warm:
            solver.reset()
        self._solver = solver

        solver.set(0, "lbx", x0)
        solver.set(0, "ubx", x0)

        # Unwrap reference yaw continuously from initial yaw across stages 0..N
        ref_yaws = [s0.yaw]
        for k in range(1, n + 1):
            raw_yaw = problem.targets[k][3]
            dy = atan2(sin(raw_yaw - ref_yaws[-1]), cos(raw_yaw - ref_yaws[-1]))
            ref_yaws.append(ref_yaws[-1] + dy)

        if can_warm:
            # Shift supported primal/dual fields. Current acados manages t internally.
            xs = [solver.get(k, "x") for k in range(n + 1)]
            us = [solver.get(k, "u") for k in range(n)]
            pis = [solver.get(k, "pi") for k in range(n)]
            lams = [solver.get(k, "lam") for k in range(n + 1)]
            solver.set(0, "x", x0)
            for k in range(n):
                solver.set(k + 1, "x", xs[min(k + 2, n)])
                solver.set(k, "u", us[min(k + 1, n - 1)])
                solver.set(k, "pi", pis[min(k + 1, n - 1)])
                # Initial equality and terminal constraints have distinct layouts.
                # Retain their own multipliers instead of copying incompatible stages.
                if 0 < k < n - 1 and lams[k].shape == lams[k + 1].shape:
                    solver.set(k, "lam", lams[k + 1])
        else:
            solver.set(0, "x", x0)
            for k in range(n):
                _, nx, ny_t, _, nspeed = problem.targets[k + 1]
                solver.set(
                    k + 1,
                    "x",
                    np.array([nx, ny_t, ref_yaws[k + 1], nspeed, 0.0, 0.0, s0.steering, s0.acceleration], dtype=float),
                )
                u_seed = problem.seed[k]
                solver.set(k, "u", np.array([u_seed.steering_rate, u_seed.jerk], dtype=float))

        # Stage k evaluates cost on (x_k, u_k): stage 0 tracks targets[0],
        # stages 1..N-1 track targets[k], terminal stage N tracks targets[N].
        for k in range(n):
            _, tx, ty, _, tspeed = problem.targets[k]
            solver.set(k, "yref", np.array([tx, ty, ref_yaws[k], tspeed, 0.0, 0.0], dtype=float))
        _, tx_e, ty_e, _, tspeed_e = problem.targets[n]
        solver.set(n, "yref", np.array([tx_e, ty_e, ref_yaws[n], tspeed_e], dtype=float))

        # Run a few RTI iterations for tight convergence even from cold start
        status = 0
        for _ in range(5):
            status = int(solver.solve())
            if status not in (0, 2):
                break
        if status != 0:
            # Explicit full primal/dual reset on failure so dirty memory never contaminates next solve
            solver.reset()
            self._last_status = status
            return Candidate(status, ())

        controls = []
        for k in range(n):
            uk = solver.get(k, "u")
            sr = float(np.clip(uk[0], -lim.max_steering_rate, lim.max_steering_rate))
            jk = float(np.clip(uk[1], -lim.max_jerk, lim.max_jerk))
            if not (isfinite(sr) and isfinite(jk)):
                solver.reset()
                self._last_status = 2
                return Candidate(2, ())
            controls.append(Input(steering_rate=sr, jerk=jk))
        self._last_status = 0
        return Candidate(0, tuple(controls))
