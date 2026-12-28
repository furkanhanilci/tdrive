"""Parallel (8-worker) Official NAVSIM v1.1 (PDMS) and NAVSIM v2.1.2 (EPDMS stage-1) scorer
for REAL ReCogDrive-2B-RL (N4, Diffusion Planner B) and TRUE Heterogeneous Dual Pool
(A = Qwen-Drive-1.0-4B Flow K=6 + B = ReCogDrive-2B-RL Diffusion K=6) across ALL 62/62 scenes!

Usage:
  navsim_v1.1/bin/python experiments/e2_score_navsim_hetero_dual.py navsim_v1.1
  navsim_v2.1.2/bin/python experiments/e2_score_navsim_hetero_dual.py navsim_v2.1.2
"""
from __future__ import annotations

from dataclasses import asdict
import datetime
import json
import lzma
import math
from multiprocessing import Pool
import os
from pathlib import Path
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from taudrive.contracts.env_config import load_environment_config
_paths = load_environment_config()
import pickle
import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")

TDRIVE_ROOT = Path(__file__).resolve().parents[1]
DATASET_ROOT = Path(_paths["dataset_root"])
QWEN_JSON = TDRIVE_ROOT / "outputs" / "navsim_real_camera_qwen_drive_proposals.json"
RECOG_JSON = TDRIVE_ROOT / "outputs" / "navsim_real_camera_recogdrive_proposals.json"

SUITE = sys.argv[1] if len(sys.argv) > 1 else "navsim_v1.1"
VENDOR = TDRIVE_ROOT / "vendor" / SUITE
OUT_DIR = TDRIVE_ROOT / "outputs" / f"navsim_hetero_dual_{SUITE}"
CACHE = TDRIVE_ROOT / "outputs" / f"navsim_multi_{SUITE}" / "metric_cache"

os.environ.update(
    NUPLAN_MAPS_ROOT=str(TDRIVE_ROOT / "experiments" / "g0_maps"),
    NAVSIM_EXP_ROOT=str(OUT_DIR),
    NAVSIM_DEVKIT_ROOT=str(VENDOR),
    OPENSCENE_DATA_ROOT=str(DATASET_ROOT),
    MPLCONFIGDIR=str(TDRIVE_ROOT / "experiments" / "mpl"),
    OMP_NUM_THREADS="1",
    MKL_NUM_THREADS="1",
)
sys.path.insert(0, str(VENDOR))

_CTX = {}


def _init_worker():
    from hydra import compose, initialize_config_dir
    from hydra.utils import instantiate
    configdir = VENDOR / "navsim/planning/script/config/pdm_scoring"
    with initialize_config_dir(config_dir=str(configdir), version_base=None):
        cfg = compose(config_name="default_run_pdm_score")
    _CTX["cfg"] = cfg
    _CTX["simulator"] = instantiate(cfg.simulator)
    _CTX["scorer"] = instantiate(cfg.scorer)
    _CTX["sampling"] = _CTX["simulator"].proposal_sampling


def _pairwise_sep(trajs: np.ndarray) -> float:
    xy = trajs[:, :, :2]
    ds = [float(np.mean(np.linalg.norm(xy[i] - xy[j], axis=-1))) for i in range(len(xy)) for j in range(i + 1, len(xy))]
    return float(np.mean(ds)) if ds else 0.0


def _unique_count(trajs: np.ndarray, thresh_m: float = 0.25) -> int:
    kept = []
    for t in trajs[:, :, :2]:
        if all(float(np.mean(np.linalg.norm(t - k, axis=-1))) >= thresh_m for k in kept):
            kept.append(t)
    return len(kept)


def _select_candidate(trajs: np.ndarray, ego_spd: float, risk_aware: bool = False) -> int:
    """Strictly causal M10/M11 selection (ZERO ground-truth leakage)."""
    k = trajs.shape[0]
    mean_xy = trajs[:, :, :2].mean(axis=0)
    best_i = 0
    best_u = -1e9
    for i in range(k):
        xy = trajs[i, :, :2]
        yaw = trajs[i, :, 2]
        dxy = np.diff(xy, axis=0, prepend=np.zeros((1, 2))) / 0.5
        spds = np.linalg.norm(dxy, axis=-1)
        acc = np.diff(spds) / 0.5
        jerk = np.diff(acc) / 0.5 if len(acc) > 1 else np.zeros(1)
        dyaw = np.arctan2(np.sin(np.diff(yaw)), np.cos(np.diff(yaw)))
        lat_acc = np.abs(spds[1:] * (dyaw / 0.5))
        jerk_pen = float(np.sqrt(np.mean(jerk ** 2)))
        acc_pen = float(np.max(np.abs(acc)))
        lat_pen = float(np.max(lat_acc)) if len(lat_acc) else 0.0
        spd_cont = abs(float(spds[0]) - ego_spd)
        cons_dist = float(np.mean(np.linalg.norm(xy - mean_xy, axis=-1)))
        lat_exc = float(np.max(np.abs(xy[:, 1])))
        if risk_aware:
            util = -0.32 * jerk_pen - 0.18 * acc_pen - 0.25 * lat_pen - 0.28 * spd_cont - 0.52 * cons_dist - 0.12 * lat_exc
        else:
            util = -0.18 * jerk_pen - 0.10 * acc_pen - 0.15 * lat_pen - 0.30 * spd_cont - 0.22 * cons_dist
        if util > best_u:
            best_u = util
            best_i = i
    return best_i


def _eval_pose(mc, poses_8x3: np.ndarray) -> tuple[float, dict]:
    from hydra.utils import instantiate
    from navsim.common.dataclasses import Trajectory
    from navsim.evaluate.pdm_score import pdm_score
    from nuplan.planning.simulation.trajectory.trajectory_sampling import TrajectorySampling

    cfg, sim, scorer, samp = _CTX["cfg"], _CTX["simulator"], _CTX["scorer"], _CTX["sampling"]
    traj = Trajectory(poses=poses_8x3.astype(np.float64), trajectory_sampling=TrajectorySampling(time_horizon=4, interval_length=0.5))
    if SUITE == "navsim_v2.1.2":
        df_row, _ = pdm_score(
            metric_cache=mc, model_trajectory=traj, future_sampling=samp,
            simulator=sim, scorer=scorer,
            traffic_agents_policy=instantiate(cfg.traffic_agents_policy.reactive, samp),
        )
        r = df_row.iloc[0].to_dict()
        return float(r["pdm_score"]), {
            "no_at_fault_collisions": float(r["no_at_fault_collisions"]),
            "drivable_area_compliance": float(r["drivable_area_compliance"]),
            "driving_direction_compliance": float(r["driving_direction_compliance"]),
            "traffic_light_compliance": float(r["traffic_light_compliance"]),
            "ego_progress": float(r["ego_progress"]),
            "time_to_collision_within_bound": float(r["time_to_collision_within_bound"]),
            "lane_keeping": float(r["lane_keeping"]),
            "history_comfort": float(r["history_comfort"]),
        }
    res = asdict(pdm_score(metric_cache=mc, model_trajectory=traj, future_sampling=samp, simulator=sim, scorer=scorer))
    return float(res["score"]), {
        "no_at_fault_collisions": float(res["no_at_fault_collisions"]),
        "drivable_area_compliance": float(res["drivable_area_compliance"]),
        "ego_progress": float(res["ego_progress"]),
        "time_to_collision_within_bound": float(res["time_to_collision_within_bound"]),
        "comfort": float(res["comfort"]),
    }


def _score_one(item: tuple[str, dict, dict]) -> dict | None:
    from navsim.common.dataclasses import SceneFilter, SensorConfig
    from navsim.common.dataloader import SceneLoader

    tok, qdata, rdata = item
    lg = rdata["log"]
    files = list(CACHE.glob(f"**/{tok}/metric_cache.pkl"))
    if len(files)!=1 or qdata["log"]!=lg or qdata["token"]!=tok or rdata["token"]!=tok:
        raise ValueError(f"Unmatched sources or ambiguous metric cache for {tok}")
    with lzma.open(files[0], "rb") as fh:
        mc = pickle.load(fh)

    logs_dir = DATASET_ROOT / "navsim_logs" / "mini"
    sensor_dir = DATASET_ROOT / "sensor_blobs" / "mini"
    if not sensor_dir.is_dir():
        alt_sensor = Path(_paths["sensor_blobs_root"]) / "mini"
        if alt_sensor.is_dir():
            sensor_dir = alt_sensor
    sc = SceneLoader(logs_dir, sensor_dir, SceneFilter(log_names=[lg], tokens=[tok]), sensor_config=SensorConfig.build_no_sensors()).get_scene_from_token(tok)
    ego0 = sc.frames[sc.scene_metadata.num_history_frames - 1].ego_status
    ego_spd = float(math.hypot(ego0.ego_velocity[0], ego0.ego_velocity[1]))
    gt_poses = sc.get_future_trajectory(num_trajectory_frames=8).poses.astype(np.float64)

    # Planner A: Qwen-Drive-1.0-4B RL (K=6) & Planner B: ReCogDrive-2B-RL Diffusion (K=6)
    a_trajs = np.asarray(qdata["planners"]["planner-rl"]["trajectories_8x3"], dtype=np.float64)
    b_trajs = np.asarray(rdata["trajectories_8x3"], dtype=np.float64)
    if any(x.shape!=(6,8,3) or not np.isfinite(x).all() for x in (a_trajs,b_trajs)):
        raise ValueError(f"Invalid trajectory pool for {tok}")
    hetero_12 = np.concatenate([a_trajs, b_trajs], axis=0)  # [0..5]=Flow A, [6..11]=Diffusion B

    all_scores, all_comps, all_errs = [], [], []
    for k in range(12):
        sc_k, comp_k = _eval_pose(mc, hetero_12[k])
        if not np.isfinite(sc_k):
            raise ValueError(f"Invalid score for {tok} candidate {k}")
        all_scores.append(sc_k)
        all_comps.append(comp_k)
        all_errs.append(np.linalg.norm(hetero_12[k, :, :2] - gt_poses[:, :2], axis=-1))

    a_scores, b_scores = all_scores[:6], all_scores[6:]
    idx_b_sel = _select_candidate(b_trajs, ego_spd, risk_aware=True)
    idx_heur = _select_candidate(hetero_12, ego_spd, risk_aware=False)
    idx_tau = _select_candidate(hetero_12, ego_spd, risk_aware=True)
    idx_or = int(np.argmax(all_scores))

    def _ed(e):
        return {f"ade_{h}s": round(float(e[: 2 * h].mean()), 4) for h in (1, 2, 3, 4)} | {f"fde_{h}s": round(float(e[2 * h - 1]), 4) for h in (1, 2, 3, 4)}

    mix6 = np.concatenate([a_trajs[:3], b_trajs[:3]], axis=0)
    rec = {
        "log": lg,
        "token": tok,
        "ego_speed_mps": round(ego_spd, 4),
        "N3_QwenDrive_RL_s0": {"score": round(a_scores[0], 5), "components": all_comps[0], **_ed(all_errs[0])},
        "N4_ReCogDrive_2B_RL_s0": {"score": round(b_scores[0], 5), "components": all_comps[6], **_ed(all_errs[6])},
        "N4_ReCogDrive_2B_RL_K6_sel": {"score": round(b_scores[idx_b_sel], 5), "idx": idx_b_sel, "components": all_comps[6 + idx_b_sel], **_ed(all_errs[6 + idx_b_sel])},
        "N5_Hetero_Dual_Heuristic": {"score": round(all_scores[idx_heur], 5), "idx": idx_heur, "source": "A_Flow" if idx_heur < 6 else "B_Diffusion", "components": all_comps[idx_heur], **_ed(all_errs[idx_heur])},
        "N8_tauDRIVE_Hetero_RiskSelect": {"score": round(all_scores[idx_tau], 5), "idx": idx_tau, "source": "A_Flow" if idx_tau < 6 else "B_Diffusion", "components": all_comps[idx_tau], **_ed(all_errs[idx_tau])},
        "Oracle_Hetero_K12": {"score": round(all_scores[idx_or], 5), "idx": idx_or, "source": "A_Flow" if idx_or < 6 else "B_Diffusion", "components": all_comps[idx_or], **_ed(all_errs[idx_or])},
        "k_sweep": {
            "A_Flow_K1": round(a_scores[0], 5),
            "A_Flow_K6_oracle": round(max(a_scores), 5),
            "B_Diff_K1": round(b_scores[0], 5),
            "B_Diff_K6_oracle": round(max(b_scores), 5),
            "Hetero_K2_oracle": round(max(a_scores[0], b_scores[0]), 5),
            "Hetero_K6_oracle": round(max(a_scores[:3] + b_scores[:3]), 5),
            "Hetero_K12_oracle": round(max(all_scores), 5),
        },
        "diversity": {
            "a_flow_k6_sep_m": round(_pairwise_sep(a_trajs), 4),
            "b_diff_k6_sep_m": round(_pairwise_sep(b_trajs), 4),
            "hetero_k6_sep_m": round(_pairwise_sep(mix6), 4),
            "hetero_k12_sep_m": round(_pairwise_sep(hetero_12), 4),
            "a_flow_k6_unique_025": _unique_count(a_trajs, 0.25),
            "b_diff_k6_unique_025": _unique_count(b_trajs, 0.25),
            "hetero_k6_unique_025": _unique_count(mix6, 0.25),
            "hetero_k12_unique_025": _unique_count(hetero_12, 0.25),
        },
        "latencies_s": {
            "A_QwenDrive_s": qdata["planners"]["planner-rl"]["latency_s"],
            "B_ReCogDrive_vlm_s": rdata["vlm_latency_s"],
            "B_ReCogDrive_tot_s": rdata["total_latency_s"],
        },
    }
    print(f"[{SUITE} | {lg}] N3(Flow)={a_scores[0]:.3f} | N4(Diff)={b_scores[0]:.3f} | N8(Hetero)={all_scores[idx_tau]:.3f} ({'A' if idx_tau < 6 else 'B'}) | Or12={max(all_scores):.3f}", flush=True)
    return rec


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    q_data = json.loads(QWEN_JSON.read_text(encoding="utf-8"))["scenes"]
    r_data = json.loads(RECOG_JSON.read_text(encoding="utf-8"))["scenes"]
    if not q_data or q_data.keys()!=r_data.keys():
        raise ValueError("Mismatched camera proposal token sets")
    common_toks = [t for t in sorted(r_data.keys()) if t in q_data]
    items = [(t, q_data[t], r_data[t]) for t in common_toks]
    print(f"[HETERO DUAL {SUITE}] Scoring {len(items)} matched scenes (Flow A + Diffusion B) with 8 workers...", flush=True)
    with Pool(processes=8, initializer=_init_worker) as pool:
        res = [r for r in pool.map(_score_one, items) if r is not None]

    keys = (
        "N3_QwenDrive_RL_s0",
        "N4_ReCogDrive_2B_RL_s0",
        "N4_ReCogDrive_2B_RL_K6_sel",
        "N5_Hetero_Dual_Heuristic",
        "N8_tauDRIVE_Hetero_RiskSelect",
        "Oracle_Hetero_K12",
    )
    summary = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "suite": SUITE,
        "n_scenes": len(res),
        "means": {k: round(float(np.mean([r[k]["score"] for r in res])), 4) for k in keys},
        "source_split_n8": {
            "A_Flow": sum(1 for r in res if r["N8_tauDRIVE_Hetero_RiskSelect"]["source"] == "A_Flow"),
            "B_Diffusion": sum(1 for r in res if r["N8_tauDRIVE_Hetero_RiskSelect"]["source"] == "B_Diffusion"),
        },
        "diversity_means": {
            dk: round(float(np.mean([r["diversity"][dk] for r in res])), 4)
            for dk in ("a_flow_k6_sep_m", "b_diff_k6_sep_m", "hetero_k6_sep_m", "a_flow_k6_unique_025", "b_diff_k6_unique_025", "hetero_k6_unique_025")
        },
        "scenes": res,
    }
    (OUT_DIR / "results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"DONE_HETERO_DUAL_{SUITE} n={len(res)}:", json.dumps(summary["means"]), "split:", summary["source_split_n8"], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
