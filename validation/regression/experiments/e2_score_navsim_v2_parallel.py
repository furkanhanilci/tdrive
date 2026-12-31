"""Parallel (6-worker) Official NAVSIM v2.1.2 (EPDMS stage-1) scorer for all 62 real-camera Qwen-Drive scenes."""
from __future__ import annotations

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
PROPOSALS_JSON = TDRIVE_ROOT / "outputs" / "navsim_real_camera_qwen_drive_proposals.json"
SUITE = "navsim_v2.1.2"
VENDOR = TDRIVE_ROOT / "vendor" / SUITE
OUT_DIR = TDRIVE_ROOT / "outputs" / f"navsim_qwendrive_{SUITE}"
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


def _select_candidate(trajs: np.ndarray, ego_speed: float, risk_aware: bool = True) -> int:
    best_i, best_u = 0, -1e18
    for i in range(trajs.shape[0]):
        xy = trajs[i, :, :2]
        yaw = trajs[i, :, 2]
        diffs = np.diff(np.vstack([np.zeros((1, 2)), xy]), axis=0)
        speeds = np.linalg.norm(diffs, axis=-1) / 0.5
        accels = np.diff(speeds) / 0.5
        jerks = np.diff(accels) / 0.5
        dyaw = np.arctan2(np.sin(np.diff(yaw)), np.cos(np.diff(yaw)))
        lat_acc = np.abs(speeds[1:] * (dyaw / 0.5))
        disp = float(np.linalg.norm(xy[-1]))
        dev = float(np.mean(np.abs(xy[:, 1])))
        if risk_aware:
            u = 0.15 * min(disp, 40.0) - 0.6 * float(np.max(lat_acc)) - 0.15 * float(np.max(np.abs(jerks))) - 0.4 * dev - 0.35 * abs(speeds[0] - ego_speed)
        else:
            u = 0.18 * min(disp, 40.0) - 0.25 * float(np.max(lat_acc)) - 0.2 * dev
        if u > best_u:
            best_u, best_i = u, i
    return best_i


def _score_one(item: tuple[str, dict]) -> dict | None:
    from hydra.utils import instantiate
    from navsim.common.dataclasses import SceneFilter, SensorConfig, Trajectory
    from navsim.common.dataloader import SceneLoader
    from navsim.evaluate.pdm_score import pdm_score
    from nuplan.planning.simulation.trajectory.trajectory_sampling import TrajectorySampling

    tok, sdata = item
    lg = sdata["log"]
    files = list(CACHE.glob(f"**/{tok}/metric_cache.pkl"))
    if not files:
        return None
    with lzma.open(files[0], "rb") as fh:
        mc = pickle.load(fh)

    logs_dir = DATASET_ROOT / "navsim_logs" / "mini"
    sensor_dir = DATASET_ROOT / "sensor_blobs" / "mini"
    sc = SceneLoader(logs_dir, sensor_dir, SceneFilter(log_names=[lg], tokens=[tok]), sensor_config=SensorConfig.build_no_sensors()).get_scene_from_token(tok)
    ego0 = sc.frames[sc.scene_metadata.num_history_frames - 1].ego_status
    ego_spd = float(math.hypot(ego0.ego_velocity[0], ego0.ego_velocity[1]))
    gt_poses = sc.get_future_trajectory(num_trajectory_frames=8).poses.astype(np.float64)

    rl_trajs = np.asarray(sdata["planners"]["planner-rl"]["trajectories_8x3"], dtype=np.float64)
    sft_trajs = np.asarray(sdata["planners"]["planner-sft"]["trajectories_8x3"], dtype=np.float64)
    mixed_12 = np.concatenate([rl_trajs, sft_trajs], axis=0)

    all_scores, all_comps, all_errs = [], [], []
    cfg, sim, scorer, samp = _CTX["cfg"], _CTX["simulator"], _CTX["scorer"], _CTX["sampling"]
    ts = TrajectorySampling(time_horizon=4, interval_length=0.5)
    for k in range(12):
        traj = Trajectory(poses=mixed_12[k].astype(np.float64), trajectory_sampling=ts)
        df_row, _ = pdm_score(
            metric_cache=mc, model_trajectory=traj, future_sampling=samp,
            simulator=sim, scorer=scorer,
            traffic_agents_policy=instantiate(cfg.traffic_agents_policy.reactive, samp),
        )
        r = df_row.iloc[0].to_dict()
        all_scores.append(float(r["pdm_score"]))
        all_comps.append({
            "no_at_fault_collisions": float(r["no_at_fault_collisions"]),
            "drivable_area_compliance": float(r["drivable_area_compliance"]),
            "driving_direction_compliance": float(r["driving_direction_compliance"]),
            "traffic_light_compliance": float(r["traffic_light_compliance"]),
            "ego_progress": float(r["ego_progress"]),
            "time_to_collision_within_bound": float(r["time_to_collision_within_bound"]),
            "lane_keeping": float(r["lane_keeping"]),
            "history_comfort": float(r["history_comfort"]),
        })
        all_errs.append(np.linalg.norm(mixed_12[k, :, :2] - gt_poses[:, :2], axis=-1))

    rl_scores, sft_scores = all_scores[:6], all_scores[6:]
    idx_heur = _select_candidate(mixed_12, ego_spd, risk_aware=False)
    idx_tau = _select_candidate(mixed_12, ego_spd, risk_aware=True)
    idx_rl_sel = _select_candidate(rl_trajs, ego_spd, risk_aware=True)
    idx_sft_sel = _select_candidate(sft_trajs, ego_spd, risk_aware=True)
    idx_or = int(np.argmax(all_scores))

    def _ed(e):
        return {f"ade_{h}s": round(float(e[: 2 * h].mean()), 4) for h in (1, 2, 3, 4)} | {f"fde_{h}s": round(float(e[2 * h - 1]), 4) for h in (1, 2, 3, 4)}

    rec = {
        "log": lg, "token": tok, "ego_speed_mps": round(ego_spd, 4),
        "N3_QwenDrive_RL_s0": {"score": round(rl_scores[0], 5), "components": all_comps[0], **_ed(all_errs[0])},
        "N3b_QwenDrive_SFT_s0": {"score": round(sft_scores[0], 5), "components": all_comps[6], **_ed(all_errs[6])},
        "N5_Dual_Heuristic": {"score": round(all_scores[idx_heur], 5), "idx": idx_heur, "components": all_comps[idx_heur], **_ed(all_errs[idx_heur])},
        "N8_tauDRIVE_RiskSelect": {"score": round(all_scores[idx_tau], 5), "idx": idx_tau, "components": all_comps[idx_tau], **_ed(all_errs[idx_tau])},
        "Oracle_Best_K12": {"score": round(all_scores[idx_or], 5), "idx": idx_or, "components": all_comps[idx_or], **_ed(all_errs[idx_or])},
        "k_sweep": {
            "RL_K2_oracle": round(max(rl_scores[:2]), 5), "RL_K6_oracle": round(max(rl_scores[:6]), 5),
            "SFT_K2_oracle": round(max(sft_scores[:2]), 5), "SFT_K6_oracle": round(max(sft_scores[:6]), 5),
            "Mixed_K2_oracle": round(max(rl_scores[0], sft_scores[0]), 5),
            "Mixed_K6_oracle": round(max(rl_scores[:3] + sft_scores[:3]), 5),
            "Mixed_K12_oracle": round(max(all_scores), 5),
            "RL_K6_selected": round(rl_scores[idx_rl_sel], 5), "SFT_K6_selected": round(sft_scores[idx_sft_sel], 5),
            "Mixed_K12_selected": round(all_scores[idx_tau], 5),
        },
        "diversity": {
            "rl_k6_sep_m": round(_pairwise_sep(rl_trajs), 4),
            "sft_k6_sep_m": round(_pairwise_sep(sft_trajs), 4),
            "mixed_k6_sep_m": round(_pairwise_sep(np.concatenate([rl_trajs[:3], sft_trajs[:3]], axis=0)), 4),
            "rl_k6_unique_025": _unique_count(rl_trajs, 0.25),
            "sft_k6_unique_025": _unique_count(sft_trajs, 0.25),
            "mixed_k6_unique_025": _unique_count(np.concatenate([rl_trajs[:3], sft_trajs[:3]], axis=0), 0.25),
        },
    }
    print(f"[v2.1.2 | {lg}] RL={rl_scores[0]:.3f} | SFT={sft_scores[0]:.3f} | tauDRIVE={all_scores[idx_tau]:.3f} | Or12={max(all_scores):.3f}", flush=True)
    return rec


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prop_data = json.loads(PROPOSALS_JSON.read_text(encoding="utf-8"))
    items = list(prop_data["scenes"].items())
    print(f"[NAVSIM v2.1.2 PARALLEL] Scoring {len(items)} scenes with 6 workers...", flush=True)
    with Pool(processes=6, initializer=_init_worker) as pool:
        res = [r for r in pool.map(_score_one, items) if r is not None]

    summary = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "suite": SUITE,
        "n_scenes": len(res),
        "means": {
            k: round(float(np.mean([r[k]["score"] for r in res])), 4)
            for k in ("N3_QwenDrive_RL_s0", "N3b_QwenDrive_SFT_s0", "N5_Dual_Heuristic", "N8_tauDRIVE_RiskSelect", "Oracle_Best_K12")
        },
        "scenes": res,
    }
    (OUT_DIR / "results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"DONE_QWEN_NAVSIM_{SUITE}_PARALLEL n={len(res)}:", json.dumps(summary["means"]), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
