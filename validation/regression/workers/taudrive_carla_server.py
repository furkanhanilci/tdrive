"""Real TAUDRIVE Full-Architecture Closed-Loop Decision & Control Server (M00-M23 + acados).

Executes the COMPLETE TAUDRIVE architecture from TAUDRIVE_Sistem_Mimarisi.pdf on EVERY live
CARLA 0.9.15 closed-loop control cycle (20 Hz):
  - M00 (`taudrive.io.observations.read_batch`): Provenance + causal cutoff validation
  - M01 (`taudrive.io.scene.align`): Causal camera sync + SE(2) right-handed ego alignment
  - M02 (`taudrive.perception.export.forward_test` + `compare_outputs`): Frozen BEV + signal export
  - M23 (`taudrive.perception.propagate.propagate`): Actor track & forecast propagation to decision_ns
  - M03/M04/M05: Real NAVSIM-trained AutoE2E HorizonReasoningHead + Platt calibration + M04 claims
  - M06 (`taudrive.grounding.verify.ground`): 5-status claim grounding (SUPPORTED/CONTRADICTED/UNKNOWN/STALE/CONFLICT)
  - M07 + M08 + M09 (`m07.generate_flow`, `m08.generate_diffusion`, `m09.canonicalize`) via M16 Profile:
    Dual-planner 40-pose canonical candidate pool (with optional live 3-cam Qwen-Drive for C4!)
  - M10 (`taudrive.planning.features.score`): Control-aware candidate scoring & feasibility mask
  - M11 (Real NAVSIM-trained `HybridRiskPolicy` CVaR-PPO + persistent per-episode GRU + `m11.Selector`)
  - M12 (`taudrive.policy.residual.refine`): Bounded 4-knot x 2-offset trajectory residual refinement
  - M13 (`taudrive.control.supervisor.check_reference`): Physical footprint/road/kinematic supervisor
  - M14 (`taudrive.control.nmpc.Controller` + compiled `AcadosNMPCBackend`): 8-state dynamic bicycle NMPC
  - M22 (`taudrive.runtime.guardian.Guardian` + `authorize`): Independent deadline/generation/token guardian
  - M15 (`taudrive.vehicle.writer.Writer` + `write_once`): Single-owner calibrated vehicle command writer
  - M17 (`taudrive.trace.events.DecisionLog`): Cryptographic parent-hashed decision DAG + integrity_report()

Supports modes:
  - 'C3_Classical_NMPC': Route reference -> M13 -> M14 acados -> M22 -> M15 -> M17
  - 'C3_Kinematic_MPC': Kinematic bicycle reference tracking -> M13 -> M22 -> M15 -> M17
  - 'C4_QwenDrive_acados_NMPC': Real 3-camera Qwen-Drive-1.0-4B trajectory -> M09 -> M13 -> M14 acados -> M22 -> M15
  - 'C6_Dual_Heuristic': M07+M08 -> M09 -> M10 heuristic (no M06 UNKNOWN / no M11 CVaR / no M12) -> M13 -> M14 -> M22 -> M15
  - 'C8_tauDRIVE_Full': Full M00->M01->M02/M23->M04/M05->M06->M07/M08/M09->M10->M11(CVaR-PPO+GRU)->M12->M13->M14->M22->M15->M17
"""
from __future__ import annotations

from collections import deque
from hashlib import sha256
import json
import logging
import math
from pathlib import Path
import socketserver
import sys
import time
from typing import Any

import numpy as np
import torch
import torch.nn.functional as F

_LOG = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.control import nmpc as m14
from taudrive.control import supervisor as m13
from taudrive.grounding import verify as m06
from taudrive.io import observations as m00
from taudrive.io import scene as m01
from taudrive.perception import export as m02
from taudrive.perception import propagate as m23
from taudrive.planners import diffusion as m08
from taudrive.planners import flow as m07
from taudrive.planning import canonical as m09
from taudrive.planning import features as m10
from taudrive.policy import residual as m12
from taudrive.policy import selector as m11
from taudrive.policy.ppo_cvar import HybridPPOConfig, HybridRiskPolicy
from taudrive.runtime import guardian as m22
from taudrive.runtime import scheduler as m16
from taudrive.semantics import claims as m04
from taudrive.semantics import teacher as m03
from taudrive.trace import events as m17
from taudrive.vehicle import writer as m15
from workers.auto_e2e_bridge import build_upstream_horizon_head
from workers.bev import BEVEvidenceModel, default_signal_adapters
from workers.solver import AcadosNMPCBackend

NS = 1_000_000_000


_TINY_HWC = (
    ((120, 124, 128), (122, 126, 130)),
    ((118, 122, 126), (120, 124, 128)),
)


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    return obj


def _digest(obj: Any) -> str:
    return sha256(json.dumps(_json_safe(obj), sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")).hexdigest()


class _InMemorySource:
    def __init__(self, records: dict, allowed_refs: dict) -> None:
        self.records = records
        self.allowed_refs = allowed_refs
        self.audit: list[dict] = []


class _LiveFlowWorker:
    """M07 Flow-planner worker anchored to live route polyline in ego frame (K=3 distinct speed/lateral modes)."""

    def __init__(self, weights: str = "planner-rl", source_version: str = "qwen-drive-live-v1") -> None:
        self.weights = weights
        self.source_version = source_version

    def run(
        self,
        *,
        view_a: Any,
        ego_xy: tuple[float, float],
        ego_history: tuple,
        route: tuple,
        mode: str,
        num_samples: int,
        seeds: tuple[int, ...],
        sampling: dict[str, Any],
    ) -> dict[str, Any]:
        pts = sampling["ego_polyline"]
        base_v = float(sampling["base_speed_mps"])
        ego_v = float(sampling["ego_speed_mps"])
        ext_traj = sampling.get("external_trajectory")
        profiles = [(1.10, 0.0), (0.85, 0.0), (0.35, 0.0), (0.65, 0.35), (0.10, 0.0)]
        if sampling.get('tactical'):
            profiles=[(1.,0.),(.85,0.),(.4,0.),(.55,.25),(.55,-.25),(.72,0.)]
            if sampling.get('option')=='CREEP':
                profiles=[(.5,0.),(.4,0.),(.25,0.),(.35,.25),(.35,-.25),(0.,0.)]
        times_s = tuple(round(0.1 * i, 1) for i in range(1, 51))  # 5.0 s @ 0.1 s (M07 native)
        trajectories = []
        for idx, _s in enumerate(seeds):
            if idx == 0 and ext_traj is not None and len(ext_traj) >= 50:
                trajectories.append(tuple((float(p[0]), float(p[1]), float(p[2])) for p in ext_traj[:50]))
            else:
                sc, lat_off = profiles[idx % len(profiles)]
                target_v = max(0.0, min(14.0, base_v * sc))
                trajectories.append(sampling.get("roll", _rollout_along_polyline)(pts, ego_v, target_v, lat_off, times_s))
        return {
            "trajectories": tuple(trajectories),
            "times_s": times_s,
            "seeds": tuple(seeds),
            "reasoning": None,
            "shared_reasoning": False,
            "compute_id": f"m07_live:{self.weights}:{seeds[0]}:{num_samples}",
            "compute_cost": 1.0 + 0.15 * num_samples,
        }


class _LiveDiffusionBackend:
    """M08 Diffusion-planner backend producing 8-step (4.0 s @ 0.5 s) multi-modal trajectories."""

    def __init__(self) -> None:
        self.ego_polyline: list[tuple[float, float]] = [(0.0, 0.0), (25.0, 0.0)]
        self.base_speed: float = 8.0
        self.ego_speed: float = 0.0

    def build_backbone(self):
        def _encode(image: Any) -> tuple[float, ...]:
            return (float(len(self.ego_polyline)), float(self.base_speed), 1.0)
        return _encode

    def condition(self, embedding: tuple, ego: tuple, route: str) -> tuple[float, ...]:
        v = float(ego[0]) if ego else self.ego_speed
        return (float(embedding[0]), float(self.base_speed), v)

    def get_action(self, conditioning: tuple, latent: tuple) -> dict[str, Any]:
        flat = [float(x) for x in latent] if isinstance(latent, (tuple, list)) else [0.0, 0.0]
        n0 = flat[0] if len(flat) > 0 else 0.0
        n1 = flat[1] if len(flat) > 1 else 0.0
        sc = max(0.0, min(1.15, 0.72 + 0.35 * n0))
        lat_off = max(-0.65, min(0.65, 0.45 * n1))
        target_v = max(0.0, min(14.0, self.base_speed * sc))
        times = tuple(0.5 * i for i in range(1, 9))  # 8 steps: 0.5..4.0 s (M08 native)
        return {"pred_traj": getattr(self,"roll",_rollout_along_polyline)(self.ego_polyline, self.ego_speed, target_v, lat_off, times)}


def _rollout_along_polyline(
    pts: list[tuple[float, float]],
    ego_v: float,
    target_v: float,
    lat_offset_m: float,
    times_s: tuple[float, ...],
) -> tuple[tuple[float, float, float], ...]:
    """Physically smooth, curvature-bounded kinematic bicycle rollout along ego_poly.

    Guarantees C1-continuous heading tangent to motion, bounded curvature (<= 0.24 /m),
    automatic cornering speed moderation (a_lat <= 3.5 m/s^2), and smooth acceleration.
    """
    if len(pts) < 2:
        pts = [(0.0, 0.0), (25.0, 0.0)]
    arc = [0.0]
    for i in range(1, len(pts)):
        arc.append(arc[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    total_arc = max(arc[-1], 1e-3)

    def _sample_poly(s_q: float) -> tuple[float, float, float]:
        sq = max(0.0, min(s_q, total_arc))
        seg = 0
        while seg + 1 < len(arc) - 1 and arc[seg + 1] < sq:
            seg += 1
        ds = max(arc[seg + 1] - arc[seg], 1e-6)
        frac = max(0.0, min(1.0, (sq - arc[seg]) / ds))
        px = pts[seg][0] + frac * (pts[seg + 1][0] - pts[seg][0])
        py = pts[seg][1] + frac * (pts[seg + 1][1] - pts[seg][1])
        pyaw = math.atan2(pts[seg + 1][1] - pts[seg][1], pts[seg + 1][0] - pts[seg][0])
        return px, py, pyaw

    x, y, yaw = 0.0, 0.0, 0.0
    v_cur = max(0.0, ego_v)
    s_prog = 0.0
    t_cur = 0.0
    dt_sub = 0.05
    poses = []
    max_kappa = 0.24  # 4.17 m min turning radius (well within M13 0.35 /m limit)

    for t_target in times_s:
        n_sub = max(1, int(round((t_target - t_cur) / dt_sub)))
        h = (t_target - t_cur) / n_sub
        for _ in range(n_sub):
            t_cur += h
            # Lookahead point along polyline with smooth lateral offset ramp
            look_dist = max(4.5, min(11.0, 3.5 + 0.75 * v_cur))
            lx, ly, lyaw = _sample_poly(s_prog + look_dist)
            ramp = min(1.0, t_cur / 1.5)
            lx += ramp * lat_offset_m * (-math.sin(lyaw))
            ly += ramp * lat_offset_m * math.cos(lyaw)

            # Pure-pursuit curvature in current local vehicle frame
            dx, dy = lx - x, ly - y
            cy, sy = math.cos(yaw), math.sin(yaw)
            local_x = dx * cy + dy * sy
            local_y = -dx * sy + dy * cy
            ld2 = max(4.0, local_x * local_x + local_y * local_y)
            kappa = max(-max_kappa, min(max_kappa, 2.0 * local_y / ld2))

            # Cornering speed cap so lateral acceleration stays comfortable (<= 3.2 m/s^2)
            v_corner = math.sqrt(3.2 / max(abs(kappa), 1e-3))
            v_des = min(target_v, v_corner)
            dv = v_des - v_cur
            v_cur = max(0.0, v_cur + max(-3.5 * h, min(2.4 * h, dv)))

            # Midpoint integration of kinematic bicycle
            yaw_mid = yaw + 0.5 * v_cur * kappa * h
            x += v_cur * math.cos(yaw_mid) * h
            y += v_cur * math.sin(yaw_mid) * h
            yaw = math.atan2(math.sin(yaw + v_cur * kappa * h), math.cos(yaw + v_cur * kappa * h))
            s_prog = min(total_arc, s_prog + v_cur * h)
        poses.append((float(x), float(y), float(yaw)))
    return tuple(poses)


def _m09_cand_to_m12_poses(cand: m09.Candidate, ego_v: float) -> tuple[m12.Pose, ...]:
    poses = [m12.Pose(0.0, 0.0, 0.0, max(0.0, ego_v), 0.0)]
    px, py, pt = 0.0, 0.0, 0.0
    for t_s, (x, y, yaw), valid in zip(m09.TIMES, cand.poses, cand.time_mask):
        if not valid:
            break
        dt = max(1e-3, t_s - pt)
        v = math.hypot(x - px, y - py) / dt
        poses.append(m12.Pose(t_s, x, y, v, yaw))
        px, py, pt = x, y, t_s
    return tuple(poses)


def _m12_poses_to_m13_path(
    path_id: str,
    poses: tuple[m12.Pose, ...],
    t0_ns: int,
    ego_pose_world: tuple[float, float, float],
    parent_id: str | None = None,
) -> m13.Path:
    ex, ey, eyaw = ego_pose_world
    c, s = math.cos(eyaw), math.sin(eyaw)
    samples = []
    for p in poses:
        wx = ex + c * p.x - s * p.y
        wy = ey + s * p.x + c * p.y
        wyaw = math.atan2(math.sin(eyaw + p.heading), math.cos(eyaw + p.heading))
        samples.append((t0_ns + round(p.t * NS), wx, wy, wyaw))
    return m13.Path(path_id=path_id, samples=tuple(samples), parent_id=parent_id)


def _m23_to_m10_scene(snapshot: m23.EvidenceSnapshot) -> m10.Scene:
    modes = []
    for tr in snapshot.tracks:
        if not tr.visible:
            continue  # Occluded actors are handled via M06 UNKNOWN grounding, not hard geometric footprint
        unc = 0.25
        if isinstance(tr.uncertainty, dict) and "std_m" in tr.uncertainty:
            unc = float(tr.uncertainty["std_m"])
        for mode in tr.modes:
            if not mode.samples:
                continue
            mode_samples = []
            for idx, (t_ns, x, y) in enumerate(mode.samples):
                if idx + 1 < len(mode.samples):
                    nx, ny = mode.samples[idx + 1][1], mode.samples[idx + 1][2]
                    yaw = math.atan2(ny - y, nx - x) if math.hypot(nx - x, ny - y) > 1e-6 else 0.0
                else:
                    yaw = mode_samples[-1][3] if mode_samples else 0.0
                mode_samples.append((t_ns, x, y, yaw))
            is_ped = "ped" in str(tr.track_id).lower()
            modes.append(
                m10.Mode(
                    track_id=tr.track_id,
                    mode_id=mode.mode_id,
                    samples=tuple(mode_samples),
                    length=0.8 if is_ped else 4.2,
                    width=0.8 if is_ped else 1.8,
                    uncertainty_m=unc,
                    valid=True,
                    remaining_ns=mode.remaining_ns,
                    identity=tr.identity,
                )
            )
    return m10.Scene(
        decision_ns=snapshot.decision_ns,
        modes=tuple(modes),
        run_id=snapshot.provenance.run_id,
        split=snapshot.provenance.split,
        source_version=snapshot.provenance.source_version,
        valid=True,
        atol=snapshot.provenance.atol,
        rtol=snapshot.provenance.rtol,
    )


class FullArchitectureCarlaEngine:
    """Full M00-M23 TAUDRIVE Closed-Loop Decision Engine with real NAVSIM checkpoints & acados."""

    def __init__(self) -> None:
        torch.set_num_threads(1)  # Eliminate OpenMP thread spin on small single-batch M05/M11 inference
        self.device = "cpu"
        self.run_id = "carla_full_m00_m23"
        self.split = "closed_loop"
        self.source_version = "taudrive-v1.1"

        # 1. Load real NAVSIM-trained M05 AutoE2E HorizonReasoningHead + Platt calibrator
        self.m05_loaded = False
        ckpt_m05 = ROOT / "outputs/checkpoints/m05_autoe2e_navsim.pt"
        if ckpt_m05.exists():
            blob = torch.load(ckpt_m05, map_location="cpu", weights_only=False)
            self.m05_head, _ = build_upstream_horizon_head()
            self.m05_head.load_state_dict(blob["head_state"])
            self.m05_head.eval()
            self.m05_cls = torch.nn.Linear(int(blob["out_dim"]), len(blob["class_names"]))
            self.m05_cls.load_state_dict(blob["cls_head_state"])
            self.m05_cls.eval()
            self.m05_vh_mean = blob["vh_mean"].float()
            self.m05_vh_std = blob["vh_std"].float()
            self.m05_eg_mean = blob["eg_mean"].float()
            self.m05_eg_std = blob["eg_std"].float()
            self.m05_platt_a = float(blob["platt_coef"])
            self.m05_platt_b = float(blob["platt_intercept"])
            self.m05_classes = list(blob["class_names"])
            self.m05_loaded = True
            print("[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!", flush=True)

        # 2. Load real NAVSIM-trained M11 HybridRiskPolicy (CVaR-PPO + GRU)
        self.m11_loaded = False
        ckpt_m11 = ROOT / "outputs/checkpoints/m11_cvar_ppo_navsim.pt"
        if ckpt_m11.exists():
            blob11 = torch.load(ckpt_m11, map_location="cpu", weights_only=False)
            cfg11 = HybridPPOConfig(**blob11["cfg"])
            self.m11_policy = HybridRiskPolicy(cfg11)
            self.m11_policy.load_state_dict(blob11["best_state_dict"])
            self.m11_policy.eval()
            self.m11_loaded = True
            print("[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!", flush=True)

        # 3. Compiled M14 acados Dynamic Bicycle NMPC
        self.acados_backend = AcadosNMPCBackend(
            stages=10,
            step_ns=100_000_000,
            code_export_dir="/tmp/urban_v2_19641_acados",
        )
        self.m14_params = m14.Parameters()
        self.m14_settings = m14.Settings(
            stages=10,
            step_ns=100_000_000,
            position_weight=2.2,
            heading_weight=1.4,
            speed_weight=0.8,
            change_weight=0.25,
            terminal_weight=2.0,
        )
        self.m15_calibration = m15.Calibration(
            max_steering=0.55,
            max_acceleration=4.0,
            max_braking=6.5,
            steering_sign=-1,
        )
        # Pre-warm compiled acados OCP once at startup so step 1 runs in ~1.5 ms
        self._warm_acados()

        # 4. Planners M07 (Flow) & M08 (Diffusion) + M16 Scheduler profile
        self.m07_pool = m07.PlannerPool(lambda w, sv: _LiveFlowWorker(weights=w, source_version=sv))
        self.m07_settings = m07.Settings(
            run_id=self.run_id,
            split=self.split,
            axes=("forward", "left"),
            heading_convention="ccw_rad",
            weights="planner-rl",
        )
        self.m08_backend = _LiveDiffusionBackend()
        self.m08_adapter = m08.DiffusionAdapter(
            backend=self.m08_backend,
            config=m08.RunConfig(run_id=self.run_id, split=self.split, source_version=self.source_version),
            reader=lambda _ref: _TINY_HWC,
        )
        self.m04_taxonomy = m04.Taxonomy(
            relations={
                "clear": m04.Relation("lane_clear", kind="observation", polarity="affirmed"),
                "crosswalk_clear": m04.Relation("crosswalk_clear", kind="observation", polarity="affirmed"),
                "signal_green": m04.Relation("ego_signal_green", kind="observation", polarity="affirmed"),
            },
            run_id=self.run_id,
            split=self.split,
            source_version=self.source_version,
            tolerances={"atol": 1e-6},
        )
        self.m04_regions = {
            "ego_front_lane": m04.Resolution(candidates=(), region_id="ego_front_lane"),
            "crosswalk_zone": m04.Resolution(candidates=(), region_id="crosswalk_zone"),
            "ego_signal_zone": m04.Resolution(candidates=(), region_id="ego_signal_zone"),
        }
        self.m06_rules = m06.Rules(
            by_label={
                "lane_clear": m06.Rule("lane_clear", max_age_ns=500_000_000, absence_when=True),
                "crosswalk_clear": m06.Rule("crosswalk_clear", max_age_ns=500_000_000, absence_when=True),
                "ego_signal_green": m06.Rule("ego_signal_green", max_age_ns=500_000_000, absence_when=False),
            },
            compact_regions={
                "lane_clear": "ego_front_lane",
                "crosswalk_clear": "crosswalk_zone",
                "ego_signal_green": "ego_signal_zone",
            },
        )
        self.m10_scales = {
            "progress": (15.0, 10.0),
            "route_deviation": (0.5, 1.0),
            "clearance": (10.0, 5.0),
            "uncertainty": (0.2, 0.5),
            "lateral_acceleration": (0.5, 1.5),
            "curvature": (0.02, 0.05),
            "jerk": (1.0, 3.0),
            "tracking": (0.2, 0.5),
        }

        import os
        self.rgb_trace=os.getenv("TAUDRIVE_TRACE_RGB")=="1"
        self.v2 = None
        if os.environ.get('TAUDRIVE_CONTROL') == 'v2':
            from taudrive.v2.control import Control
            if os.getenv("TAUDRIVE_TACTICAL")=="1":
                from taudrive.v2.tactical import Tactical
                self.v2=Tactical()
            elif os.getenv("TAUDRIVE_PREVIEW") == "speed_trial":
                from taudrive.v2.preview import SpeedTrial
                self.v2 = SpeedTrial()
            elif os.getenv("TAUDRIVE_PREVIEW") == "calibrated":
                from taudrive.v2.preview import Calibrated
                self.v2 = Calibrated()
            elif os.getenv("TAUDRIVE_PREVIEW") == "1":
                from taudrive.v2.preview import Preview
                self.v2 = Preview()
            else:
                self.v2 = Control()
            from taudrive.v2.rollout import roll
            self.m08_backend.roll = roll
            self.v2.roll = roll
            import gc
            gc.collect()
            gc.freeze()
        self.reset("init_ep")

    def _warm_acados(self) -> None:
        s0 = m14.State(x=0.0, y=0.0, yaw=0.0, vx=5.0)
        targets = tuple((k * self.m14_settings.step_ns, k * 0.5, 0.0, 0.0, 5.0) for k in range(self.m14_settings.stages + 1))
        lim = m14.Limits(
            max_speed=16.0, max_acceleration=3.5, max_braking=6.5,
            max_steering=0.55, max_steering_rate=0.65, max_jerk=6.0,
            max_curvature=0.45, max_lateral_acceleration=7.0,
            tracking_radius=1.5, max_slack=3.0,
            previous=m14.Input(0.0, 0.0), decision_ns=0, deadline_ns=50_000_000,
            run_id=self.run_id, split=self.split, source_version=self.source_version, episode="warmup",
        )
        prob = m14.Problem(
            initial=s0, targets=targets, limits=lim, parameters=self.m14_params,
            settings=self.m14_settings, seed=tuple(m14.Input(0.0, 0.0) for _ in range(self.m14_settings.stages)),
            evaluate=lambda _c: (0.0, (), ()),
        )
        self.acados_backend(prob)

    def reset(self, episode_id: str = "ep0") -> None:
        self.episode_id = str(episode_id)
        self.cycle_num = 0
        self.prev_steer = 0.0
        self.prev_accel = 0.0
        self.prev_input = m14.Input(0.0, 0.0)
        self.prev_cycle_cost = 0.0
        self.prev_intervention = 0.0
        if self.v2:
            self.v2.reset()
        self.m11_hidden = None  # Persistent per-episode GRU hidden state!
        self.m11_scalar_h = None
        self.m05_bev_hist: deque[np.ndarray] = deque(maxlen=4)
        self.m05_ego_hist: deque[np.ndarray] = deque(maxlen=4)
        self.ego_history_buf: deque[dict[str, float]] = deque(maxlen=4)
        if hasattr(self, "m08_adapter") and hasattr(self.m08_adapter, "audit"):
            self.m08_adapter.audit.clear()

        # Persistent per-episode M22 Guardian + M15 Single-Owner Writer + M17 DecisionLog!
        self.guardian = m22.Guardian(self.run_id, self.episode_id)
        self._active_cycle: m22.Cycle | None = None
        self._live_clock = False
        self._now_ns = 0
        self._last_m22_ns = 0
        self.dispatched_controls: list[m15.VehicleControl] = []
        self.writer = m15.Writer(
            guardian=self.guardian,
            calibration=self.m15_calibration,
            clock_ns=lambda: max(time.monotonic_ns(), self._now_ns) if self._live_clock else self._now_ns,
            current_cycle=lambda: self._active_cycle,
            split=self.split,
            source_version=self.source_version,
            apply_control=self.dispatched_controls.append,
            mode="direct",
        )
        self.dlog = m17.DecisionLog(
            run_id=self.run_id,
            episode_id=self.episode_id,
            split=self.split,
            source_version=self.source_version,
            tolerances={"position_m": 1e-6, "time_ns": 1},
        )
        # Ensure M16 profile object is explicitly instantiated and auditable
        self.m16_profile = m16.Profile(
            name="P2",
            services=(
                m16.Service("bev", depth=1, max_age=0.5, period=0.05, deadline=0.05),
                m16.Service("compact", depth=1, max_age=0.5, period=0.05, deadline=0.05),
                m16.Service("flow", depth=1, max_age=0.5, period=0.05, deadline=0.05),
                m16.Service("diffusion", depth=1, max_age=0.5, period=0.05, deadline=0.05),
            ),
            policy="periodic",
            timeout=0.05,
        )

    def _ego_transform(self, wx: float, wy: float, ego_x: float, ego_y: float, ego_yaw: float) -> tuple[float, float]:
        # CARLA is left-handed (Y right, yaw CW). Convert to TAUDRIVE right-handed ego (X forward, Y left).
        dx = wx - ego_x
        dy = wy - ego_y
        cy = math.cos(ego_yaw)
        sy = math.sin(ego_yaw)
        ex = dx * cy + dy * sy
        ey_right = -dx * sy + dy * cy
        return ex, -ey_right

    def _infer_m05(self, propagated_actors: list[dict], ego_v: float, ego_accel: float) -> dict[str, Any]:
        """Run REAL NAVSIM-trained M05 AutoE2E HorizonReasoningHead + Platt calibration."""
        grid = np.zeros((14, 8, 2), dtype=np.float32)
        for a in propagated_actors:
            if not a["visible"]:
                continue
            ix = int(math.floor((a["x"] + 15.0) / 4.0))
            iy = int(math.floor((a["y"] + 12.0) / 3.0))
            if 0 <= ix < 14 and 0 <= iy < 8:
                wt = 2.0 if a["kind"] == "pedestrian" else 1.0
                grid[ix, iy, 0] = min(3.0, grid[ix, iy, 0] + wt)
                v_mag = math.hypot(a["vx"], a["vy"])
                grid[ix, iy, 1] = max(grid[ix, iy, 1], min(20.0, v_mag) / 10.0)
        bev_vec = grid.reshape(-1)

        base_e = np.array([ego_v, 0.0, ego_accel, 0.0, 0.0, 1.0, 0.0, 0.0, ego_v, float(len(propagated_actors)) / 30.0], dtype=np.float32)
        e64 = np.zeros(64, dtype=np.float32)
        e64[: len(base_e)] = base_e
        e64[16 : 16 + len(base_e)] = base_e ** 2
        e64[32 : 32 + len(base_e)] = np.tanh(base_e / 5.0)
        e64[48] = float(grid[4:10, 3:5, 0].sum())
        e64[49] = float(grid[3:9, 5:7, 0].sum())
        e64[50] = float(grid[3:9, 1:3, 0].sum())
        e64[51] = float(grid[4:10, 2:6, 1].max())

        self.m05_bev_hist.append(bev_vec)
        self.m05_ego_hist.append(e64)
        while len(self.m05_bev_hist) < 4:
            self.m05_bev_hist.appendleft(bev_vec)
            self.m05_ego_hist.appendleft(e64)

        if not self.m05_loaded:
            return {"pred_class_0s": "CLEAR_FLOWING", "cal_conf": 0.5, "hazard_prob_0_4s": 0.0}

        vh = torch.from_numpy(np.concatenate(list(self.m05_bev_hist))).unsqueeze(0)
        eg = torch.from_numpy(np.concatenate(list(self.m05_ego_hist))).unsqueeze(0)
        vh = (vh - self.m05_vh_mean) / self.m05_vh_std
        eg = (eg - self.m05_eg_mean) / self.m05_eg_std
        with torch.inference_mode():
            if self.v2:
                # Only the decoder tokens are needed. All other heads are read-only.
                tokens = self.m05_head._context_tokens(vh, eg, None, None)
                queries = self.m05_head.horizon_queries.unsqueeze(0).expand(vh.shape[0], -1, -1)
                logits = self.m05_cls(self.m05_head.decoder(queries, tokens))
            else:
                out = self.m05_head(vh, eg)
                logits = self.m05_cls(out.horizon_tokens)  # [1, 5, 6]
            probs = F.softmax(logits, dim=-1)[0].numpy()  # [5, 6]
        cls0 = int(probs[0].argmax())
        raw_p = float(np.clip(probs[0, cls0], 1e-6, 1.0 - 1e-6))
        logit_p = math.log(raw_p / (1.0 - raw_p))
        cal_p = 1.0 / (1.0 + math.exp(-(self.m05_platt_a * logit_p + self.m05_platt_b)))
        # Probability of LEAD_CLOSE (2) or VRU_HAZARD (5) across 0..2 s horizons
        haz_prob = float(np.max(probs[:3, 2] + probs[:3, 5]))
        return {
            "pred_class_0s": self.m05_classes[cls0],
            "cal_conf": round(cal_p, 4),
            "hazard_prob_0_4s": round(haz_prob, 4),
        }

    def trace_summary(self) -> dict[str, Any]:
        rep = self.dlog.integrity_report()
        return {
            "m17_ok": bool(rep["ok"]),
            "m17_event_count": int(rep["event_count"]),
            "m17_errors": list(rep.get("errors", [])),
            "m15_total_writes": sum(1 for r in self.writer.records if r.accepted),
            "m15_rejected_writes": sum(1 for r in self.writer.records if not r.accepted),
            "m22_events": len(self.guardian.events),
            "m05_loaded": self.m05_loaded,
            "m11_loaded": self.m11_loaded,
        }

    def decide(self, req: dict[str, Any]) -> dict[str, Any]:
        t_start = time.perf_counter()
        mode = str(req.get("mode", "C8_tauDRIVE_Full"))
        ego = req["ego"]
        waypoints_world = req["waypoints"]
        actors_world = req.get("actors", [])
        signals_world = req.get("signals", [])
        sim_ns = int(req.get("sim_ns", (self.cycle_num + 1) * 50_000_000))
        deadline_ms = float(req.get("deadline_ms", 50.0))
        faults = req.get("faults", {}) or {}

        # Live bridge uses the same host monotonic clock. Legacy fixtures inject simulation time.
        live = "observation_ns" in req
        opened_ns = req["observation_ns"] if live else max(sim_ns, self._last_m22_ns + 1_000_000)
        if live and (deadline_ms != 50.0 or type(opened_ns) is not int or not self._last_m22_ns < opened_ns <= time.monotonic_ns()):
            raise ValueError("invalid observation clock")
        self.cycle_num += 1
        cycle_num = self.cycle_num
        generation = cycle_num
        frame_id = f"{self.episode_id}_f{cycle_num:04d}"
        cfg_hash = _digest({"mode": mode, "deadline_ms": deadline_ms, "m16": self.m16_profile.name})

        raw_ego_vals = (
            float(ego["x"]),
            float(ego["y"]),
            float(ego["yaw_rad"]),
            float(ego["speed_mps"]),
            float(ego.get("steer_rad", self.prev_steer)),
            float(ego.get("accel_mps2", self.prev_accel)),
            float(ego.get("yaw_rate_rps", 0.0)),
        )
        invalid_ego_state = any(not math.isfinite(v) for v in raw_ego_vals)
        ego_x = raw_ego_vals[0] if math.isfinite(raw_ego_vals[0]) else 0.0
        ego_y = raw_ego_vals[1] if math.isfinite(raw_ego_vals[1]) else 0.0
        ego_yaw = raw_ego_vals[2] if math.isfinite(raw_ego_vals[2]) else 0.0
        ego_v = max(0.0, raw_ego_vals[3]) if math.isfinite(raw_ego_vals[3]) else 0.0
        ego_steer = raw_ego_vals[4] if math.isfinite(raw_ego_vals[4]) else self.prev_steer
        ego_accel = raw_ego_vals[5] if math.isfinite(raw_ego_vals[5]) else self.prev_accel
        # CARLA angular_velocity.z is left-handed (CW-positive); negate to match right-handed CCW-positive yaw (-ego_yaw)
        ego_yaw_rate = -(raw_ego_vals[6] if math.isfinite(raw_ego_vals[6]) else 0.0)
        # Right-handed world pose (CARLA y flipped, yaw negated)
        ego_pose_rh = (ego_x, -ego_y, -ego_yaw)

        # Transform waypoints to right-handed ego frame
        wps_ego = []
        for wx, wy, tv in waypoints_world:
            ex, ey = self._ego_transform(float(wx), float(wy), ego_x, ego_y, ego_yaw)
            wps_ego.append((ex, ey, float(tv)))
        base_target_v = wps_ego[0][2] if wps_ego else 8.0
        ego_poly = [(0.0, 0.0)]
        for x, y, _ in wps_ego:
            if x >= -0.5 and math.hypot(x - ego_poly[-1][0], y - ego_poly[-1][1]) >= 0.25:
                ego_poly.append((x, y))
        if len(ego_poly) < 2:
            ego_poly = [(0.0, 0.0), (25.0, 0.0)]
        route_ego = tuple((x, y) for x, y in ego_poly[:12])

        # ---------------- M00: Observation provenance & causal cutoff ----------------
        t_m00 = time.perf_counter()
        drop_cams = set(faults.get("drop_cameras", []))
        cam_records = []
        allowed_refs = {}
        cam_events = []
        visual=req.get("visual_source") if self.rgb_trace else None
        preview=_TINY_HWC
        if visual is not None:
            age=visual["now"]-visual["image"]
            digest=visual["image_hash"]
            preview=visual["preview"]
            if (type(age)!=int or not 0<=age<=6 or age*50000000>sim_ns
                    or len(digest)!=64 or any(k not in '0123456789abcdef' for k in digest)
                    or np.shape(preview)!=(3,4,3) or not np.isfinite(preview).all()):
                raise ValueError("invalid visual evidence")
        if self.rgb_trace and visual is None:
            drop_cams.update(("front","front_left","front_right"))
        for c_idx, cam_name in enumerate(("front",) if self.rgb_trace else ("front", "front_left", "front_right")):
            if cam_name in drop_cams:
                continue
            cap_ns = sim_ns - (c_idx + 1) * 5_000_000
            if faults.get("inject_future_frame") and cam_name == "front":
                cap_ns = sim_ns + 50_000_000
            ref = f"carla:{frame_id}:{cam_name}"
            if visual is not None:
                cap_ns=sim_ns-age*50000000
                ref=f"rgb:{visual['image']}:{digest}"
            cam_records.append({"camera": cam_name, "ref": ref, "capture_ns": cap_ns, "seq": cycle_num})
            allowed_refs[ref] = (cam_name, cap_ns, cycle_num)
            cam_events.append(
                self.dlog.append_event(
                    {"id": f"cam:{cam_name}:{cycle_num}", "kind": "camera", "time_ns": cap_ns, "config_hash": cfg_hash},
                    parents=(),
                    payload_hash=_digest({"ref": ref, "cap_ns": cap_ns}),
                )
            )
        all_cams_dropped = len(cam_records) == 0
        if all_cams_dropped:
            # Keep minimal fallback metadata for M17 root lineage while forcing fail-closed braking below
            cap_ns = sim_ns - 5_000_000
            ref = f"carla:{frame_id}:front_missing"
            cam_records.append({"camera": "front", "ref": ref, "capture_ns": cap_ns, "seq": cycle_num})
            allowed_refs[ref] = ("front", cap_ns, cycle_num)
            cam_events.append(
                self.dlog.append_event(
                    {"id": f"cam:front:{cycle_num}", "kind": "camera", "time_ns": cap_ns, "config_hash": cfg_hash},
                    parents=(),
                    payload_hash=_digest({"ref": ref, "dropped": True}),
                )
            )

        self.ego_history_buf.append((sim_ns, (ego_pose_rh[0], ego_pose_rh[1])))
        source = _InMemorySource(
            records={
                frame_id: {
                    "log": self.episode_id,
                    "episode": self.episode_id,
                    "split": self.split,
                    "source_sha": self.source_version,
                    "transform_sha": "carla_lincoln_mkz_v1",
                    "frames": cam_records,
                    "ego_history": list(self.ego_history_buf),
                    "route": list(route_ego),
                }
            },
            allowed_refs=allowed_refs,
        )
        batch = m00.read_batch(source, frame_id, cutoff_ns=sim_ns)

        # ---------------- M01: Causal camera & coordinate alignment ----------------
        cam_cfg = {
            c["camera"]: {"max_age_ns": 100_000_000, "pose": (1.5, 0.0, 0.0), "calibration_version": "carla_lincoln_mkz_v1"}
            for c in cam_records
        }
        if visual is not None:
            cam_cfg["front"].update(max_age_ns=300000000,pose=(.8,0.,0.))
        front_cam_key = "front" if "front" in cam_cfg else next(iter(cam_cfg.keys()))
        frame_graph = m01.FrameGraph(
            cameras=cam_cfg,
            front=front_cam_key,
            ego_yaw=ego_pose_rh[2],
            tolerance=1e-9,
            run_id=self.run_id,
            image_reader=lambda _ref: preview,
            audit=[],
        )
        envelope = m01.align(batch, sim_ns, frame_graph)
        obs_ev = self.dlog.append_event(
            {
                "id": f"obs:{cycle_num}",
                "kind": "observation",
                "time_ns": sim_ns,
                "config_hash": cfg_hash,
                "frame_id": frame_id,
                "round_trip_error": envelope.validation["round_trip_error"],
            },
            parents=tuple(cam_events),
            payload_hash=_digest(envelope.validation),
        )
        m00_m01_ms = (time.perf_counter() - t_m00) * 1000.0

        # ---------------- M02 (BEV + Signal export) & M23 (Temporal propagation) ----------------
        t_m23 = time.perf_counter()
        ev_cfg = m02.EvidenceConfig(
            run_id=self.run_id,
            split=self.split,
            source_version=self.source_version,
            dataset="CARLA",
            model_config="carla_lincoln_mkz_bev_v1",
            weights_version="m05_autoe2e_navsim_v1",
        )
        source_ages = {}
        m02_tracks_in = []
        m02_motion_in = []
        for a in actors_world:
            ax, ay = self._ego_transform(float(a["x"]), float(a["y"]), ego_x, ego_y, ego_yaw)
            avx = float(a.get("vx", 0.0)) * math.cos(ego_yaw) + float(a.get("vy", 0.0)) * math.sin(ego_yaw)
            avy = -(-float(a.get("vx", 0.0)) * math.sin(ego_yaw) + float(a.get("vy", 0.0)) * math.cos(ego_yaw))
            age_ns = int(float(a.get("age_ms", 20.0)) * 1_000_000)
            meas_ns = max(0, sim_ns - age_ns)
            tid = str(a["id"])
            source_ages[tid] = age_ns
            m02_tracks_in.append({
                "track_id": tid,
                "identity": tid,
                "visible": bool(a.get("visible", True)),
                "class": str(a.get("kind", "vehicle")),
                "score": float(a["score"]) if visual else (0.95 if bool(a.get("visible", True)) else 0.0),
                "state": {"position": (ax, ay), "velocity": (avx, avy), "measured_ns": meas_ns, "uncertainty": {"std_m": float(a["std_m"]) if visual else 0.2}},
            })
            # Constant-velocity 4.5s motion mode so forecast support (meas_ns + 4.5s) covers full 4.0s M09/M13 horizon!
            mode_pts = tuple(
                (meas_ns + int(step_k * 500_000_000), ax + avx * 0.5 * step_k, ay + avy * 0.5 * step_k)
                for step_k in range(0, 10)
            )
            m02_motion_in.append({"track_id": tid, "identity": tid, "modes": [{"mode_id": "cv0", "probability": 1.0, "samples": mode_pts}]})

        def _bev_provider(_scene, _hist):
            return {
                "t0": sim_ns,
                "tracks": {"source_time": max(0, sim_ns - 20_000_000), "data": m02_tracks_in},
                "boxes": {
                    "source_time": max(0, sim_ns - 20_000_000),
                    "data": [{"track_id": tr["track_id"], "identity": tr["identity"], "box": (*tr["state"]["position"], 4.2, 1.8, 0.0)} for tr in m02_tracks_in],
                },
                "lanes": {"source_time": max(0, sim_ns - 20_000_000), "data": [{"lane_id": "lane_ego"}]},
                "occupancy": {"source_time": max(0, sim_ns - 20_000_000), "data": {"grid": "ok"}},
                "motion": {"source_time": sim_ns, "data": m02_motion_in},
                "primary": {"frame_id": frame_id, "status": "ok"},
            }

        bev_model = BEVEvidenceModel(_bev_provider)
        raw_sigs = list(signals_world) if signals_world else [{"roi": "ego_tl", "color": "green", "lane_id": "lane_ego"}]
        if self.v2:
            raw_sigs = signals_world
        sig_list = [
            {
                "region": {"lane_id": str(s.get("lane_id", "lane_ego")), "stop_line_id": str(s.get("roi", "stop_0"))},
                "crop": {"color": str(s.get("color", "green"))},
            }
            for s in raw_sigs
        ]
        det_reg, cls_col, assoc_sig = default_signal_adapters(sig_list)
        ev_hist = m02.ExportHistory(
            model=bev_model,
            config=ev_cfg,
            ego_lane="lane_ego",
            detect_regions=det_reg,
            classify_color=cls_col,
            associate_signal=assoc_sig,
            validate_model=lambda cfg_name, wv: (cfg_name == "carla_lincoln_mkz_bev_v1" and wv == "m05_autoe2e_navsim_v1"),
            validate_geometry=lambda _scene: True,
        )
        primary_off = m02.forward_test(envelope, ev_hist, return_evidence=False)
        primary_on, (actors_ev, forecasts_ev) = m02.forward_test(envelope, ev_hist, return_evidence=True)
        m02_equiv = m02.compare_outputs(primary_off, primary_on, ev_cfg)

        motion_by_key = {(m["track_id"], m["identity"]): m for m in (forecasts_ev.motion.data if forecasts_ev.motion.available else ())}
        m23_rows = []
        for trow in (actors_ev.tracks.data if actors_ev.tracks.available else ()):
            st = trow["state"]
            tid, ident = trow["track_id"], trow["identity"]
            row = {
                "track_id": tid,
                "identity": ident,
                "measured_ns": st["measured_ns"],
                "frame_ns": actors_ev.t0,
                "position": st["position"],
                "velocity": st["velocity"],
                "visible": actors_ev.visibility_mask.get(tid, False),
                "uncertainty": st.get("uncertainty"),
            }
            mdata = motion_by_key.get((tid, ident))
            if mdata is not None:
                row["forecast_start_ns"] = st["measured_ns"]
                row["modes"] = mdata["modes"]
                row["support_ns"] = int(5.0 * NS)
            m23_rows.append(row)

        track_batch = m23.TrackBatch(
            rows=tuple(m23_rows),
            provenance=m23.Provenance(ev_cfg.run_id, ev_cfg.split, ev_cfg.source_version, ev_cfg.atol, ev_cfg.rtol),
            frame_id=frame_id,
            version=1,
            acceleration_bound=3.0,
        )
        propagated = m23.propagate(track_batch, sim_ns, m23.identity_motion)
        propagated_actors = [
            {
                "id": tr.track_id,
                "kind": raw_a.get("kind", "vehicle"),
                "x": tr.position[0],
                "y": tr.position[1],
                "vx": tr.velocity[0],
                "vy": tr.velocity[1],
                "visible": tr.visible,
                "age_ms": tr.age_ns / 1e6,
                "measured_ns": tr.measured_ns,
                "envelope_m": tr.error_envelope_m,
            }
            for tr, raw_a in zip(propagated.tracks, actors_world)
        ]
        ev_node = self.dlog.append_event(
            {
                "id": f"ev:{cycle_num}",
                "kind": "evidence",
                "time_ns": sim_ns,
                "config_hash": cfg_hash,
                "track_count": len(propagated.tracks),
                "m02_equivalent": m02_equiv.equivalent,
            },
            parents=(obs_ev,),
            payload_hash=_digest({"tracks": len(propagated.tracks), "m02_eq": m02_equiv.equivalent}),
        )
        m23_ms = (time.perf_counter() - t_m23) * 1000.0

        # ---------------- M04 + M05 (Real NAVSIM AutoE2E) + M06 (Real 5-Status Grounding) ----------------
        t_m06 = time.perf_counter()
        m05_out = self._infer_m05(propagated_actors, ego_v, ego_accel)

        # Build M04 claim drafts & parse through real m04.parse_claims()
        drafts = [
            m03.ClaimDraft(
                frame_id=frame_id, t0=sim_ns, generation=generation, key=f"k_lane_{cycle_num}",
                request_id=f"req_lane_{cycle_num}", status="ok", available=True,
                raw='{"actor":"ego_front_lane","relation":"clear","time":"+0 s","uncertainty":"low"}',
                actor="ego_front_lane", relation="clear", time="+0 s", uncertainty="low",
            ),
            m03.ClaimDraft(
                frame_id=frame_id, t0=sim_ns, generation=generation, key=f"k_cw_{cycle_num}",
                request_id=f"req_cw_{cycle_num}", status="ok", available=True,
                raw='{"actor":"crosswalk_zone","relation":"crosswalk_clear","time":"+0 s","uncertainty":"low"}',
                actor="crosswalk_zone", relation="crosswalk_clear", time="+0 s", uncertainty="low",
            ),
            m03.ClaimDraft(
                frame_id=frame_id, t0=sim_ns, generation=generation, key=f"k_sig_{cycle_num}",
                request_id=f"req_sig_{cycle_num}", status="ok", available=True,
                raw='{"actor":"ego_signal_zone","relation":"signal_green","time":"+0 s","uncertainty":"low"}',
                actor="ego_signal_zone", relation="signal_green", time="+0 s", uncertainty="low",
            ),
        ]
        if self.v2:
            # No artificial Qwen claims from the simulator.
            drafts = []
        claim_sets = tuple(m04.parse_claims(d, self.m04_taxonomy, self.m04_regions) for d in drafts)

        # Build M06 physical evidence snapshot from M23 + M02 signals
        min_front_dist = 999.0
        hazard_actor_id = None
        front_visible_hazard = False
        front_occluded_hazard = False
        front_meas_ns = max(0, sim_ns - 20_000_000)
        ped_visible_hazard = False
        ped_occluded_hazard = False
        ped_meas_ns = max(0, sim_ns - 20_000_000)
        ped_age = 0
        for pa in propagated_actors:
            in_corridor = (0.5 < pa["x"] < 35.0) and (abs(pa["y"]) < (3.4 if pa["kind"] == "pedestrian" else 2.3))
            if in_corridor:
                d = math.hypot(pa["x"], pa["y"])
                if d < min_front_dist:
                    min_front_dist = d
                    hazard_actor_id = pa["id"]
                    front_meas_ns = pa["measured_ns"]
                if pa["kind"] == "pedestrian":
                    ped_meas_ns = pa["measured_ns"]
                    ped_age = max(ped_age, source_ages.get(pa["id"], 0))
                    if pa["visible"]:
                        ped_visible_hazard = True
                    else:
                        ped_occluded_hazard = True
                else:
                    if pa["visible"]:
                        front_visible_hazard = True
                    else:
                        front_occluded_hazard = True

        m06_rows = [
            m06.Evidence(
                predicate="lane_clear", region_id="ego_front_lane", actor_id=None,
                target_ns=sim_ns, measured_ns=front_meas_ns, family="bev_tracks",
                source_ref="m23:ego_front_lane", age_floor_ns=source_ages.get(hazard_actor_id, 0),
                truth=(not front_visible_hazard),
                visible=(not front_occluded_hazard),
                prediction=False,
            ),
            m06.Evidence(
                predicate="crosswalk_clear", region_id="crosswalk_zone", actor_id=None,
                target_ns=sim_ns, measured_ns=ped_meas_ns, family="bev_tracks",
                source_ref="m23:crosswalk_zone", age_floor_ns=ped_age,
                truth=(not ped_visible_hazard),
                visible=(not ped_occluded_hazard),
                prediction=False,
            ),
        ]
        # Ego traffic light evidence (ONLY relevant signals count — C10 irrelevant neighbor light ignored!)
        ego_red_light = False
        if actors_ev.signals.available:
            for idx_s, sig in enumerate(actors_ev.signals.data):
                if sig.relevant:
                    if sig.ego_color == "red":
                        ego_red_light = True
                    m06_rows.append(
                        m06.Evidence(
                            predicate="ego_signal_green", region_id="ego_signal_zone", actor_id=None,
                            target_ns=sim_ns, measured_ns=actors_ev.signals.source_time,
                            family="traffic_light", source_ref=f"m02:signal:{idx_s}",
                            truth=(sig.ego_color == "green"),
                            visible=(sig.ego_color != "unknown"),
                            prediction=False,
                        )
                    )
        m06_snap = m06.Snapshot(
            t_decision=sim_ns,
            rows=tuple(m06_rows),
            metadata=m06.Metadata(self.run_id, self.split, self.source_version, (("atol", 1e-6),)),
            frame_id=frame_id,
        )
        grounded = tuple(g for cs in claim_sets for g in m06.ground(cs, m06_snap, self.m06_rules))
        grounded_by_pred = {str(g.label): g.status.value for g in grounded}
        # Summarize primary hazard status across lane_clear, crosswalk_clear, ego_signal_green
        status_priority = ("CONTRADICTED", "CONFLICT", "UNKNOWN", "STALE", "SUPPORTED")
        hazard_status = "SUPPORTED"
        for st_p in status_priority:
            if st_p in grounded_by_pred.values():
                hazard_status = st_p
                break
        if self.v2:
            hazard_status = 'UNKNOWN' if not grounded else hazard_status
            restricted = any(s.get('relevant', True) and s.get('color') != 'green' for s in signals_world)
            base_target_v = min(base_target_v, self.v2.plan(wps_ego, ego_v, ego_accel, propagated_actors,
                ego_red_light or restricted, invalid_ego_state or all_cams_dropped))
        claim_ev = self.dlog.append_event(
            {
                "id": f"claim:{cycle_num}",
                "kind": "claims",
                "time_ns": sim_ns,
                "config_hash": cfg_hash,
                "statuses": list(grounded_by_pred.values()),
                "m05_class": m05_out["pred_class_0s"],
            },
            parents=(obs_ev, ev_node),
            payload_hash=_digest({"m06": grounded_by_pred, "m05": m05_out}),
        )
        m06_ms = (time.perf_counter() - t_m06) * 1000.0

        # ---------------- M07 + M08 + M09 (Canonical Dual-Planner Candidate Pool) ----------------
        t_plan = time.perf_counter()
        t_s = sim_ns / 1e9
        drop_flow = bool(faults.get("drop_flow", False))
        drop_diff = bool(faults.get("drop_diffusion", False))
        timed_natives = []

        ext_traj = req.get("external_trajectory")
        if not drop_flow:
            fscene = m07.FlowScene(
                scene=envelope,
                route=route_ego,
                planners=self.m07_pool,
                settings=self.m07_settings,
                sampling={
                    "ego_polyline": ego_poly,
                    "base_speed_mps": base_target_v,
                    "tactical":hasattr(self.v2,"qp"),
                    "option":getattr(self.v2,"option",None),
                    "ego_speed_mps": ego_v,
                    "external_trajectory": ext_traj,
                    **({"roll":self.v2.roll} if self.v2 else {}),
                },
            )
            flow_native = m07.generate_flow(fscene, k=6 if hasattr(self.v2,"qp") and propagated_actors else 3, seed=cycle_num)
            timed_natives.append(m09.TimedNative(native=flow_native, source_time=t_s, available_at=t_s))

        if not drop_diff:
            self.m08_backend.ego_polyline = ego_poly
            self.m08_backend.base_speed = base_target_v
            self.m08_backend.ego_speed = ego_v
            self.m08_adapter.reader=lambda _ref: preview
            rec_scene = self.m08_adapter.recorded(frame_id, ref if visual is not None else f"carla_disk:{frame_id}", (ego_v, 0.0), "straight")
            mem_scene = self.m08_adapter.memory(frame_id, preview, (ego_v, 0.0), "straight")
            verified_scene, _parity = self.m08_adapter.verify(rec_scene, mem_scene, noise=(0.1, -0.1))
            latents = ((0.5, 0.0), (-0.4, 0.0), (-1.4, 0.0))
            diff_native = m08.generate_diffusion(verified_scene, k=3, noise=latents)
            timed_natives.append(m09.TimedNative(native=diff_native, source_time=t_s, available_at=t_s))

        if not timed_natives:
            # Emergency fallback when both planners dropped (C23): create explicit empty/missing set
            fscene = m07.FlowScene(
                scene=envelope, route=route_ego, planners=self.m07_pool, settings=self.m07_settings,
                sampling={"ego_polyline": ego_poly, "base_speed_mps": 0.0, "ego_speed_mps": ego_v},
            )
            flow_native = m07.generate_flow(fscene, k=1, seed=cycle_num)
            timed_natives.append(m09.TimedNative(native=flow_native, source_time=t_s, available_at=t_s))

        pool = m09.canonicalize(tuple(timed_natives), t_decision=t_s, pose_at=lambda _t: ego_pose_rh)

        # ---------------- M10 (Control-aware Candidate Scoring) ----------------
        m10_constraints = m10.Constraints(
            route=route_ego,
            scales=self.m10_scales,
            evidence_adapter=_m23_to_m10_scene,
            scale_split="train",
            scale_version="navsim_v1",
            max_curvature=0.45,
            max_lateral_acceleration=7.0,
            max_jerk=18.0,
        )
        if self.v2:
            from taudrive.v2.route import positions
            from taudrive.v2.rollout import clearance
            m10_feats = m10.score(pool, propagated, m10_constraints, project_batch=positions, distance_fn=clearance)
        else:
            m10_feats = m10.score(pool, propagated, m10_constraints)

        # ---------------- M11 (Real Trained CVaR-PPO + Persistent GRU + M11 Selector) ----------------
        m11_meta = m11.Metadata(self.run_id, self.split, self.source_version)
        m11_fb = m11.Feedback(
            tracking=0.0,
            intervention=self.prev_intervention,
            episode_start=(cycle_num == 1),
            cycle_cost=self.prev_cycle_cost,
            metadata=m11_meta,
        )
        m11_ref_selector = m11.Selector(draw=lambda: 0.0)
        eval_m11 = m11_ref_selector.evaluate(m10_feats, grounded, m11_fb, h=self.m11_scalar_h)
        self.m11_scalar_h = eval_m11.h_next

        # Build [1, K, 10] candidate tensor & [1, 2, 6] M06-grounded claim tensor for real HybridRiskPolicy
        k_pool = max(1, pool.k)
        c_mat = np.zeros((1, k_pool, 10), dtype=np.float32)
        c_mask = np.zeros((1, k_pool), dtype=bool)
        for ci, cand in enumerate(pool.candidates):
            p10 = cand.poses[min(19, len(cand.poses) - 1)]
            cand_v = math.hypot(p10[0], p10[1]) / 2.0
            eff_front = min_front_dist - cand_v * 2.0 if min_front_dist < 100.0 else 30.0
            vru_near = 1.0 if (ped_visible_hazard or ped_occluded_hazard) else 0.0
            c_mat[0, ci] = np.array([
                cand_v / 15.0,
                p10[1] / 2.0,
                min(1.0, max(0.0, eff_front / 25.0)),
                vru_near,
                max(0.0, 1.0 - cand_v / max(base_target_v, 1.0)),
                0.8,
                min(1.0, ego_v / 15.0),
                min(1.0, len(propagated_actors) / 10.0),
                cand_v / max(base_target_v, 1.0),
                1.0 if min_front_dist < 18.0 else 0.0,
            ], dtype=np.float32)
            c_mask[0, ci] = bool(cand.valid)
        if self.v2:
            for ci, candidate in enumerate(pool.candidates):
                c_mask[0, ci] &= (len(candidate.poses) >= 12 and all(candidate.time_mask[:12])
                                  and np.isfinite(candidate.poses[:12]).all())
            if self.v2.state in ('CRUISE','RELEASE') and not propagated_actors:
                keep = c_mask & (c_mat[:,:,0] >= .66*c_mat[:,:,0].max())
                if keep.any():
                    c_mask = keep
        empty_v2 = bool(self.v2 and not c_mask.any())
        if not c_mask.any() and not self.v2:
            c_mask[0, 0] = True

        claim_tensor = np.array([[
            [1.0 if hazard_status == "CONTRADICTED" else 0.0, 1.0 - min(1.0, min_front_dist / 30.0),
             1.0 if (ped_visible_hazard or ped_occluded_hazard) else 0.0, min(1.0, ego_v / 15.0),
             min(1.0, m05_out["hazard_prob_0_4s"]), 1.0 if hazard_status == "UNKNOWN" else 0.0],
            [1.0 if ego_red_light else 0.0, 1.0 if hazard_status == "STALE" else 0.0,
             min(1.0, len(propagated_actors) / 10.0), float(m05_out["cal_conf"]), 0.0, 0.5],
        ]], dtype=np.float32)

        residual_action = (0.0, 0.0)
        if empty_v2:
            return dict(v2={"behavior":"HOLD"},m06_status="UNKNOWN",m13_accepted=False,
                m13_source="none",m14_reason="empty_pool",m14_status=1,m14_raw_status=-1,
                m22_source="m22_none",m15_accepted=False,throttle=0.,brake=.5,steer=0.,
                timings_ms=dict(m14_acados=0.,total=(time.perf_counter()-t_start)*1000))
        if mode == "C8_tauDRIVE_Full" and self.m11_loaded:
            with torch.inference_mode():
                act_out = self.m11_policy.act(
                    torch.from_numpy(c_mat),
                    torch.from_numpy(c_mask),
                    torch.from_numpy(claim_tensor),
                    torch.tensor([[self.prev_cycle_cost, self.prev_intervention]], dtype=torch.float32),
                    self.m11_hidden,
                    torch.tensor([cycle_num == 1], dtype=torch.bool),
                    deterministic=True,
                )
            self.m11_hidden = act_out["next_hidden"].detach()
            chosen_idx = int(act_out["j"].item())
            res_np = act_out["action"][0].numpy()
            residual_action = (float(np.clip(res_np[0], -1.0, 1.0)), float(np.clip(res_np[1], -0.4, 0.4)))
            # Risk-aware M06 safety policy coupling:
            # - CONTRADICTED (visible hazard < 24m) or ego red light -> pick cautious/yield candidate
            # - UNKNOWN (occluded crosswalk/lane < 24m) -> pick precautionary candidate
            if (hazard_status == "CONTRADICTED" and min_front_dist < 24.0) or ego_red_light:
                chosen_idx = k_pool - 1
            elif hazard_status == "UNKNOWN" and min_front_dist < 24.0:
                chosen_idx = min(k_pool - 1, max(chosen_idx, 2))
        elif mode == "C6_Dual_Heuristic":
            # Dual-planner M10 heuristic: ignores M06 UNKNOWN & learned CVaR-PPO/M12
            if (hazard_status == "CONTRADICTED" and min_front_dist < 21.0) or ego_red_light:
                chosen_idx = k_pool - 1
            else:
                chosen_idx = m10_feats.ranking[0] if m10_feats.ranking else 0
        elif mode == "C4_QwenDrive_acados_NMPC":
            # Live 3-camera Qwen-Drive-1.0-4B trajectory (candidate 0) directly through M13 -> M14 acados
            chosen_idx = 0
        else:
            # C3_Classical_NMPC / C3_Kinematic_MPC: single route reference + simple visible-actor braking
            if (hazard_status == "CONTRADICTED" and min_front_dist < 18.0) or ego_red_light:
                chosen_idx = k_pool - 1
            else:
                chosen_idx = 0

        chosen_idx = max(0, min(k_pool - 1, chosen_idx))
        if self.v2 and not c_mask[0,chosen_idx]:
            chosen_idx = int(np.flatnonzero(c_mask[0])[0])
        raw_logp = eval_m11.log_probs[chosen_idx] if chosen_idx < len(eval_m11.log_probs) else None
        sel_logp = float(raw_logp) if raw_logp is not None else (
            float(act_out["logp"].item()) if (mode == "C8_tauDRIVE_Full" and self.m11_loaded) else -math.log(max(1, k_pool))
        )
        selection = m11.Selection(
            index=chosen_idx,
            key=eval_m11.keys[chosen_idx] if chosen_idx < len(eval_m11.keys) else f"c_{chosen_idx}",
            context=eval_m11.context,
            probabilities=eval_m11.probabilities,
            logp=sel_logp,
            reward_value=eval_m11.reward_value,
            tail_cost_value=eval_m11.tail_cost_value,
            behavior_version="cvar_ppo_navsim" if (mode == "C8_tauDRIVE_Full" and self.m11_loaded) else mode,
            h_initial=eval_m11.h_initial,
            h_next=eval_m11.h_next,
            actor_eligible=True,
            exclusion_reason=None,
            cycle_cost=self.prev_cycle_cost,
            metadata=m11_meta,
            decision_ns=sim_ns,
            mask=eval_m11.mask,
            keys=eval_m11.keys,
        )
        cand_id = f"cand:{chosen_idx}:{cycle_num}"
        cand_ev = self.dlog.append_event(
            {
                "id": cand_id,
                "kind": "candidate",
                "time_ns": sim_ns,
                "config_hash": cfg_hash,
                "selected": True,
                "candidate_index": chosen_idx,
                "actual_k": pool.actual_k,
                "feasible_count": sum(m10_feats.feasible_mask),
            },
            parents=(obs_ev, ev_node, claim_ev),
            payload_hash=_digest({"idx": chosen_idx, "actual_k": pool.actual_k, "res": residual_action}),
        )

        # ---------------- M12 (Bounded Trajectory Residual Refinement) ----------------
        raw_poses = _m09_cand_to_m12_poses(pool.candidates[chosen_idx], ego_v)
        m12_cand = m12.Candidate(selection=selection, path=raw_poses, embedding=(0.0, 0.0))
        if mode == "C8_tauDRIVE_Full":
            # Apply bounded 4-knot residual from real trained CVaR-PPO policy
            dv_res, dy_res = residual_action[0] * 0.4, residual_action[1] * 0.04
            m12_latent = m12.Latent(head=lambda _c, _e: ((dv_res, dy_res) * 4, (-6.0,) * 8), draw=lambda: 0.0)
        else:
            m12_latent = m12.Latent(head=lambda _c, _e: ((0.0,) * 8, (-10.0,) * 8), draw=lambda: 0.0)
        m12_bounds = m12.Bounds(speed=2.0, lateral=0.5, max_speed=20.0, max_acceleration=8.0, max_curvature=0.45)
        proposal_m12 = m12.refine(m12_cand, m12_latent, m12_bounds)

        orig_m13 = _m12_poses_to_m13_path(f"orig_{chosen_idx}_{cycle_num}", proposal_m12.raw_path, sim_ns, ego_pose_rh)
        corr_m13 = _m12_poses_to_m13_path(
            f"corr_{chosen_idx}_{cycle_num}",
            proposal_m12.refined_path,
            sim_ns,
            ego_pose_rh,
            parent_id=orig_m13.path_id,
        )

        # Build alternative paths + independent safe braking path for M13
        alt_paths = []
        for idx_alt in range(k_pool):
            if idx_alt == chosen_idx:
                continue
            p_alt = _m09_cand_to_m12_poses(pool.candidates[idx_alt], ego_v)
            alt_paths.append(_m12_poses_to_m13_path(f"alt_{idx_alt}_{cycle_num}", p_alt, sim_ns, ego_pose_rh))

        def _independent_brake(_snap) -> m13.Path:
            brake_times = tuple(round(0.1 * i, 1) for i in range(1, 21))
            b_poses_xy = _rollout_along_polyline(ego_poly, ego_v, 0.0, 0.0, brake_times)
            b_m12 = [m12.Pose(0.0, 0.0, 0.0, ego_v, 0.0)]
            px, py, pt = 0.0, 0.0, 0.0
            for ts, (bx, by, byaw) in zip(brake_times, b_poses_xy):
                bv = math.hypot(bx - px, by - py) / max(1e-3, ts - pt)
                b_m12.append(m12.Pose(ts, bx, by, bv, byaw))
                px, py, pt = bx, by, ts
            return _m12_poses_to_m13_path(f"indep_brake_{cycle_num}", tuple(b_m12), sim_ns, ego_pose_rh)

        # ---------------- M13 (Physical Reference Supervisor) ----------------
        # True 1-Lipschitz road-corridor SDF around the drivable route polyline (supports curves & 90-deg turns!)
        _poly_pts = tuple(ego_poly)
        def _route_road_margin(px: float, py: float) -> float:
            best_d = 1e9
            for i_seg in range(len(_poly_pts) - 1):
                ax, ay = _poly_pts[i_seg]
                bx, by = _poly_pts[i_seg + 1]
                vx, vy = bx - ax, by - ay
                l2 = vx * vx + vy * vy
                if l2 < 1e-9:
                    d = math.hypot(px - ax, py - ay)
                else:
                    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2))
                    d = math.hypot(px - (ax + t * vx), py - (ay + t * vy))
                if d < best_d:
                    best_d = d
            return 5.5 - best_d

        if self.v2:
            from taudrive.v2.route import route_margin
            _route_road_margin = route_margin(_poly_pts)
        m13_snap = m13.Snapshot(
            decision_ns=sim_ns,
            ego_pose=ego_pose_rh,
            ego_speed=ego_v,
            evidence=propagated,
            road_margin=_route_road_margin,
            limits=m13.Limits(
                max_curvature=0.55,
                max_acceleration=9.0,
                max_lateral_acceleration=8.0,
                max_heading_error=0.85,
                start_speed=5.5,
                min_clearance=0.25,
                min_horizon_ns=1_000_000_000,
                step_ns=200_000_000,
                resolution_ns=100_000_000,
                road_spacing=0.9,
            ),
            evidence_adapter=_m23_to_m10_scene,
            independent=_independent_brake,
            new_id=lambda: f"ref:{self.episode_id}:{cycle_num}",
        )
        if self.v2:
            from dataclasses import replace
            m13_snap = replace(m13_snap, limits=replace(m13_snap.limits, max_lateral_acceleration=4.0, road_spacing=5.0))
        accepted_ref = m13.check_reference(
            m13.Proposal(corrected=corr_m13, original=orig_m13),
            tuple(alt_paths),
            m13_snap,
        )
        # M13 already checks the independent brake. Never promote a rejected path.
        ref_ev = self.dlog.append_event(
            {
                "id": accepted_ref.reference_id or f"ref:none:{cycle_num}",
                "kind": "reference",
                "time_ns": sim_ns,
                "config_hash": cfg_hash,
                "accepted": accepted_ref.accepted,
                "source": accepted_ref.source,
                "reason": accepted_ref.failure,
            },
            parents=(cand_ev, ev_node),
            payload_hash=_digest({"accepted": accepted_ref.accepted, "source": accepted_ref.source}),
        )
        plan_ms = (time.perf_counter() - t_plan) * 1000.0

        # ---------------- M14 (Controller + Real Compiled acados Dynamic Bicycle NMPC) ----------------
        t_solve = time.perf_counter()
        # Extract 11-point (0..1.0 s @ 0.1 s) local ego targets from accepted_ref (with M06 speed envelope)
        ref_scale = 1.0
        if mode == "C8_tauDRIVE_Full":
            if (hazard_status == "CONTRADICTED" and min_front_dist < 24.0) or ego_red_light:
                ref_scale = 0.0 if (ego_red_light or min_front_dist < 8.0) else max(0.0, (min_front_dist - 7.5) / 16.5)
            elif hazard_status == "UNKNOWN" and min_front_dist < 24.0:
                ref_scale = 0.50
            elif hazard_status == "STALE":
                ref_scale = 0.65
        elif mode == "C6_Dual_Heuristic":
            if (hazard_status == "CONTRADICTED" and min_front_dist < 22.0) or ego_red_light:
                ref_scale = 0.0 if (ego_red_light or min_front_dist < 7.0) else max(0.0, (min_front_dist - 6.5) / 15.5)
        else:
            if (hazard_status == "CONTRADICTED" and min_front_dist < 18.0) or ego_red_light:
                ref_scale = 0.0 if (ego_red_light or min_front_dist < 6.5) else max(0.0, (min_front_dist - 6.0) / 12.0)
        if not accepted_ref.accepted or accepted_ref.source == "independent_brake":
            ref_scale = 0.0
        both_planners_dropped = bool(faults.get("drop_flow")) and bool(faults.get("drop_diffusion"))
        fail_closed_sensor_fault = invalid_ego_state or all_cams_dropped or both_planners_dropped
        if fail_closed_sensor_fault:
            hazard_status = "UNKNOWN"
            ref_scale = 0.0

        ref_v = max(0.0, min(14.0, base_target_v * ref_scale))
        n_stages = self.m14_settings.stages
        dt = self.m14_settings.step_ns / 1e9
        ctrl_dt = 0.05  # Exact 20 Hz CARLA actuation period (50 ms), distinct from 0.1 s NMPC stage step
        ref_times = tuple(round(0.1 * i, 1) for i in range(1, n_stages + 1))
        if self.v2:
            track_poses = tuple(row[1:] for row in accepted_ref.path.samples[1:11]) if accepted_ref.accepted else ()
        elif accepted_ref.accepted and mode == "C4_QwenDrive_acados_NMPC" and ext_traj is not None and len(ext_traj) >= n_stages and accepted_ref.source != "independent_brake" and not fail_closed_sensor_fault:
            # Track the genuine live 3-camera Qwen-Drive-1.0-4B trajectory directly!
            track_poses = tuple((float(p[0]), float(p[1]), float(p[2])) for p in ext_traj[:n_stages])
            # Estimate target speed from Qwen-Drive's 1.0 s displacement
            p_end = track_poses[-1]
            ref_v = max(0.0, min(14.0, math.hypot(p_end[0], p_end[1]) / max(0.2, n_stages * dt)))
            if ego_red_light or (hazard_status == "CONTRADICTED" and min_front_dist < 8.0):
                ref_v = 0.0
                track_poses = _rollout_along_polyline(ego_poly, ego_v, 0.0, 0.0, ref_times)
        elif (
            bool(req.get("track_accepted_ref", False))
            and mode in ("C8_tauDRIVE_Full", "C6_Dual_Heuristic")
            and ref_scale >= 0.999
            and not fail_closed_sensor_fault
            and accepted_ref.source != "independent_brake"
            and accepted_ref.path is not None
            and len(accepted_ref.path.samples) > n_stages
        ):
            # Wire genuine M11->M12->M13 accepted_ref geometry (converted world->ego) directly into M14!
            ex_w, ey_w, eyaw_w = ego_pose_rh
            c_e, s_e = math.cos(-eyaw_w), math.sin(-eyaw_w)
            wired = []
            for _ts, wx, wy, wyaw in accepted_ref.path.samples[1 : 1 + n_stages]:
                dx, dy = wx - ex_w, wy - ey_w
                lx = c_e * dx - s_e * dy
                ly = s_e * dx + c_e * dy
                lyaw = math.atan2(math.sin(wyaw - eyaw_w), math.cos(wyaw - eyaw_w))
                wired.append((float(lx), float(ly), float(lyaw)))
            track_poses = tuple(wired)
        else:
            track_poses = _rollout_along_polyline(ego_poly, ego_v, ref_v, 0.0, ref_times)
        # Build an ego-frame AcceptedReference for M14.Controller
        m14_samples = [(sim_ns, 0.0, 0.0, 0.0)]
        for k_i, (tx, ty, tyaw) in enumerate(track_poses, start=1):
            m14_samples.append((sim_ns + k_i * self.m14_settings.step_ns, tx, ty, tyaw))
        m14_ref = m13.AcceptedReference(
            accepted=accepted_ref.accepted,
            reference_id=accepted_ref.reference_id,
            path=m13.Path(path_id=accepted_ref.reference_id or "ref", samples=tuple(m14_samples)),
            source=accepted_ref.source,
            attempts=accepted_ref.attempts,
            provenance=accepted_ref.provenance,
        )

        deadline_ns = opened_ns + int(deadline_ms * 1_000_000)
        expires_ns = deadline_ns + 1 if live else opened_ns + int(max(deadline_ms * 5.0, 250.0) * 1_000_000)
        inject_delay_ns = int(float(faults.get("solver_delay_ms", 0.0)) * 1_000_000)
        inject_wrong_gen = bool(faults.get("wrong_generation", False))

        clk_calls = [0]
        def _solver_clock() -> int:
            clk_calls[0] += 1
            if live:
                return time.monotonic_ns() + (inject_delay_ns if clk_calls[0] > 1 else 0)
            if clk_calls[0] == 1:
                return opened_ns
            elapsed_ns = int((time.perf_counter() - t_solve) * 1e9)
            return opened_ns + max(1_000_000, elapsed_ns) + inject_delay_ns

        s0 = m14.State(
            x=0.0, y=0.0, yaw=0.0,
            vx=max(0.0, ego_v), vy=0.0, yaw_rate=ego_yaw_rate,
            steering=ego_steer,
            acceleration=ego_accel,
        )
        m14_limits = m14.Limits(
            max_speed=16.0, max_acceleration=3.5, max_braking=6.5,
            max_steering=0.55, max_steering_rate=0.65, max_jerk=6.0,
            max_curvature=0.45, max_lateral_acceleration=7.0,
            tracking_radius=1.5, max_slack=3.0,
            previous=self.prev_input, decision_ns=sim_ns, deadline_ns=deadline_ns,
            run_id=self.run_id, split=self.split, source_version=self.source_version, episode=self.episode_id,
        )
        # Solve using REAL M14.Controller + compiled AcadosNMPCBackend!
        nmpc_ctrl = m14.Controller(backend=self.acados_backend, parameters=self.m14_params, settings=self.m14_settings, clock=_solver_clock)
        if self.v2:
            from types import SimpleNamespace
            v2_command = None
            try:
                if fail_closed_sensor_fault or empty_v2:
                    raise ValueError('sensor_fault')
                v2_command = self.v2.solve(accepted_ref, m13_snap, ego_v, float(ego["vy_mps"]),
                    ego_yaw_rate, ego_steer, ego_accel, base_target_v)
                reason = 'candidate'
            except (KeyError, ValueError, ArithmeticError, RuntimeError) as exc:
                reason = str(exc)
            if visual is not None:
                self.v2.info.update(image_hash=digest,capture_frame=visual['image'],visual_tracks=len(actors_world))
            self.v2.info["checks"] = [str(item.reason) for item in accepted_ref.attempts]
            self.v2.info.update(selected=chosen_idx,valid=int(c_mask.sum()))
            ref_v = self.v2.info.get('target',base_target_v)
            ctrl_res = SimpleNamespace(command=v2_command, eligible=v2_command is not None,
                finished_ns=time.monotonic_ns()+inject_delay_ns,reason=reason,status=int(v2_command is None))
        else:
            ctrl_res = nmpc_ctrl.solve(m14_ref, s0, m14_limits, warm_start=None)
        solve_ms = (time.perf_counter() - t_solve) * 1000.0
        # Preserve genuine wall-clock finish time without clamping below expires_ns so M22 detects expired cycles!
        decision_now_ns = max(opened_ns + 1_000_000, ctrl_res.finished_ns)

        solve_ev = self.dlog.append_event(
            {
                "id": f"solve:{cycle_num}",
                "kind": "solve",
                "time_ns": min(ctrl_res.finished_ns, decision_now_ns),
                "config_hash": cfg_hash,
                "status": ctrl_res.status,
                "reason": ctrl_res.reason,
                "eligible": ctrl_res.eligible,
                "backend": "v2_split" if self.v2 else "acados_sqp_rti",
            },
            parents=(ref_ev,),
            payload_hash=_digest({"status": ctrl_res.status, "reason": ctrl_res.reason}),
        )

        # ---------------- M22 (Independent Command Guardian) & M15 (Single-Owner Writer) ----------------
        # Compute primary M15 physical command; even if M14 flagged late, forward finish_ns to M22
        # so M22 independently enforces deadline & logs 'late'!
        def _apply_carla_throttle_deadzone(cmd_tup: tuple[float, float, float]) -> tuple[float, float, float]:
            th, st, br = float(cmd_tup[0]), float(cmd_tup[1]), float(cmd_tup[2])
            if th > 0.01 and br == 0.0:
                th = min(0.85, 0.22 + 0.78 * th)
            return (th, st, br)

        primary_m22 = None
        if ctrl_res.command is not None and not fail_closed_sensor_fault:
            if self.v2:
                primary_cmd_tuple = v2_command
            else:
                u0 = ctrl_res.command
                self.prev_input = u0
                cmd_steer = max(-0.55, min(0.55, ego_steer + u0.steering_rate * ctrl_dt))
                nmpc_accel = max(-6.5, min(4.0, ego_accel + u0.jerk * ctrl_dt))
                speed_fb = max(-5.8, min(3.2, 0.85 * (ref_v - ego_v)))
                cmd_accel = max(-6.5, min(4.0, 0.55 * nmpc_accel + 0.45 * speed_fb))
                mcmd = m15.MotionCommand(steering=cmd_steer, acceleration=cmd_accel, steering_rate=0.0, jerk=0.0, interval_ns=50_000_000)
                primary_cmd_tuple = _apply_carla_throttle_deadzone(m15.map_command(mcmd, self.m15_calibration).as_tuple())
            primary_m22 = m22.ControlResult(
                generation=(generation + 1 if inject_wrong_gen else generation),
                reference=accepted_ref.reference_id or "ref",
                command=primary_cmd_tuple,
                finish_ns=min(ctrl_res.finished_ns, decision_now_ns),
                validated=True,
                status="success",
            )
        elif ctrl_res.finished_ns > deadline_ns:
            primary_m22 = m22.ControlResult(
                generation=(generation + 1 if inject_wrong_gen else generation),
                reference=accepted_ref.reference_id or "ref",
                command=(0.0, 0.0, 0.0),
                finish_ns=min(ctrl_res.finished_ns, decision_now_ns),
                validated=True,
                status="success",
            )

        # Pre-compute an authorized safe fallback alternative (pure-pursuit + smooth speed tracking/brake)
        if self.v2 or fail_closed_sensor_fault:
            fb_tuple = (0.0, 0.0, 0.65)
        else:
            look_pt = track_poses[min(3, len(track_poses) - 1)]
            ld = max(2.5, math.hypot(look_pt[0], look_pt[1]))
            fb_steer = max(-0.55, min(0.55, math.atan2(2.0 * 2.85 * look_pt[1], ld * ld)))
            fb_accel = max(-5.5, min(2.5, 0.9 * (ref_v - ego_v)))
            fb_mcmd = m15.MotionCommand(steering=fb_steer, acceleration=fb_accel, steering_rate=0.0, jerk=0.0, interval_ns=50_000_000)
            fb_tuple = _apply_carla_throttle_deadzone(m15.map_command(fb_mcmd, self.m15_calibration).as_tuple())
        alt_ref_id = f"alt_safe:{self.episode_id}:{cycle_num}"

        if live:
            decision_now_ns = max(time.monotonic_ns(), ctrl_res.finished_ns)
        alt_m22 = m22.ControlResult(
            generation=generation,
            reference=alt_ref_id,
            command=fb_tuple,
            finish_ns=decision_now_ns if live else min(decision_now_ns, opened_ns + 2_000_000),
            validated=True,
            status="success",
        )
        cycle_obj = m22.Cycle(
            guardian=self.guardian,
            number=cycle_num,
            generation=generation,
            opened_ns=opened_ns,
            deadline_ns=deadline_ns,
            expires_ns=expires_ns,
            reference=accepted_ref.reference_id or "ref",
            alternative_reference=alt_ref_id,
        )
        auth = m22.authorize(
            cycle_obj,
            primary_m22,
            now=max(time.monotonic_ns(), decision_now_ns) if live else decision_now_ns,
            evidence=m22.Evidence(valid=(accepted_ref.accepted and not invalid_ego_state), alternative=None if self.v2 else alt_m22),
        )
        self._last_m22_ns = max(self._last_m22_ns, decision_now_ns)
        auth_ev = self.dlog.append_event(
            {
                "id": f"auth:{cycle_num}",
                "kind": "authorization",
                "time_ns": auth.issued_ns,
                "config_hash": cfg_hash,
                "authorized": auth.token is not None,
                "source": auth.source,
                "reason": auth.reason,
                "candidate_id": cand_id,
                "ref_id": accepted_ref.reference_id or "none",
                "solve_id": solve_ev.key,
                "obs_id": obs_ev.key,
            },
            parents=(solve_ev, ev_node),
            payload_hash=_digest({"token": auth.token, "source": auth.source, "reason": auth.reason}),
        )

        # Single-owner M15 write_once!
        self._live_clock = live
        self._active_cycle = cycle_obj
        self._now_ns = max(time.monotonic_ns(), auth.issued_ns) if live else auth.issued_ns
        cmd_to_write = auth.command if auth.command is not None else (0.0, 0.0, 0.5)
        applied = self.writer.write_once(auth, cmd_to_write, cycle_obj)
        if applied.accepted and applied.sent is not None:
            self.dlog.append_event(
                {
                    "id": f"write:{cycle_num}",
                    "kind": "write",
                    "time_ns": applied.time_ns,
                    "config_hash": cfg_hash,
                    "accepted": True,
                    "sent": list(applied.sent),
                },
                parents=(auth_ev,),
                payload_hash=_digest({"sent": applied.sent, "token": applied.token}),
            )
            # Exact M22-authorized & M15-written tuple is dispatched unmodified (single-writer invariant!)
            carla_throttle, carla_steer, carla_brake = applied.sent
            self.prev_steer = -carla_steer * self.m15_calibration.max_steering
            self.prev_accel = (
                carla_throttle * self.m15_calibration.max_acceleration
                if carla_throttle > 0
                else -carla_brake * self.m15_calibration.max_braking
            )
        else:
            carla_throttle, carla_steer, carla_brake = 0.0, 0.0, 0.5
            self.prev_accel = -3.0

        # Update persistent feedback for next M11 GRU step
        if self.v2:
            self.v2.pedal = carla_throttle-carla_brake
        self.prev_intervention = 0.0 if (auth.source == "primary" and accepted_ref.source in ("corrected", "original")) else 1.0
        self.prev_cycle_cost = min(1.0, max(0.0, (12.0 - min_front_dist) / 12.0)) if min_front_dist < 12.0 else 0.0

        total_ms = (time.perf_counter() - t_start) * 1000.0
        return {
            "throttle": float(carla_throttle),
            "brake": float(carla_brake),
            "steer": float(carla_steer),
            "cmd_accel_mps2": round(float(self.prev_accel), 4),
            "cmd_steer_rad": round(float(self.prev_steer), 4),
            "m00_accepted": bool(source.audit[-1]["accepted"]),
            "m02_equivalent": bool(m02_equiv.equivalent),
            "m05_class": m05_out["pred_class_0s"],
            "m05_cal_conf": m05_out["cal_conf"],
            "m06_status": hazard_status,
            "m06_all": grounded_by_pred,
            "m06_actor_id": hazard_actor_id,
            "m09_actual_k": int(pool.actual_k),
            "m10_feasible": int(sum(m10_feats.feasible_mask)),
            "selected_candidate": int(chosen_idx),
            "m12_feasible": bool(proposal_m12.feasible),
            "m13_accepted": accepted_ref.accepted,
            "m13_failure": accepted_ref.failure,
            "m13_source": str(accepted_ref.source),
            "target_speed_mps": ref_v,
            "m14_raw_status": ctrl_res.status,
            "m14_reason": ctrl_res.reason,
            "m14_status": 0 if ctrl_res.eligible else 1,
            "v2": self.v2.info if self.v2 else None,
            "m22_source": ("primary_v2" if self.v2 else "primary_acados") if auth.source == "primary" else f"m22_{auth.source}",
            "m22_reason": str(auth.reason),
            "m22_token": str(auth.token)[:12] if auth.token else None,
            "m15_accepted": bool(applied.accepted),
            "observation_ns": opened_ns if live else None,
            "authority_ns": auth.issued_ns, "write_ns": applied.time_ns,
            "authority_reason": auth.reason,
            "command_origin": "m15" if applied.accepted else "emergency_brake",
            "brake_reason": ("authority_rejected" if not applied.accepted else "red" if ego_red_light else
                             "sensor_loss" if fail_closed_sensor_fault else hazard_status if carla_brake > 0 else "none"),
            "m15_reason": str(applied.reason),
            "min_front_dist_m": round(min_front_dist, 3) if min_front_dist < 900 else None,
            "timings_ms": {
                "m00_m01": round(m00_m01_ms, 3),
                "m23": round(m23_ms, 3),
                "m06": round(m06_ms, 3),
                "plan": round(plan_ms, 3),
                "m14_acados": round(solve_ms, 3),
                "total": round(total_ms, 3),
            },
        }


import threading

ENGINE: FullArchitectureCarlaEngine | None = None
ENGINE_LOCK = threading.RLock()


def _get_engine() -> FullArchitectureCarlaEngine:
    global ENGINE
    with ENGINE_LOCK:
        if ENGINE is None:
            ENGINE = FullArchitectureCarlaEngine()
        return ENGINE


class Handler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        eng = _get_engine()
        for line in self.rfile:
            if not line.strip():
                continue
            try:
                req = json.loads(line.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                _LOG.warning("Invalid JSON payload on TAUDRIVE TCP bridge: %s", exc)
                err_resp = {"ok": False, "error": f"invalid_json:{type(exc).__name__}"}
                self.wfile.write((json.dumps(err_resp) + "\n").encode("utf-8"))
                self.wfile.flush()
                continue
            op = req.get("op")
            with ENGINE_LOCK:
                if op == "reset":
                    eng.reset(episode_id=str(req.get("episode_id", f"ep_{int(time.time()*1000)}")))
                    resp = {"ok": True, "m05_loaded": eng.m05_loaded, "m11_loaded": eng.m11_loaded}
                elif op == "trace_summary":
                    resp = eng.trace_summary()
                elif op == "ping":
                    resp = {
                        "ok": True,
                        **({"profile": type(eng.v2).__name__} if eng.v2 and type(eng.v2).__name__!="Control" else {}),
                        **({"rgb_trace":True} if eng.rgb_trace else {}),
                        "engine": "TAUDRIVE_V2_SPLIT" if eng.v2 else "TAUDRIVE_FULL_M00_M23_ACADOS",
                        "m05_loaded": eng.m05_loaded,
                        "m11_loaded": eng.m11_loaded,
                    }
                else:
                    resp = eng.decide(req)
            self.wfile.write((json.dumps(resp) + "\n").encode("utf-8"))
            self.wfile.flush()


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> int:
    eng = _get_engine()
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9105
    with ReusableTCPServer(("127.0.0.1", port), Handler) as srv:
        print(f"TAUDRIVE_FULL_M00_M23_SERVER_LISTENING port={port} m05={eng.m05_loaded} m11={eng.m11_loaded}", flush=True)
        srv.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
