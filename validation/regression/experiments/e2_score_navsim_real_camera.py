"""Score REAL Qwen-Drive-1.0-4B (RL, SFT, K=2/6/12, Heuristic Selection, Risk Selection, Oracle)
using the OFFICIAL NAVSIM v1.1 (PDMS) and NAVSIM v2.1.2 (EPDMS stage-1) evaluators!

Reuses the exact precomputed metric_cache from outputs/navsim_multi_{suite}/metric_cache
for bit-exact matched-token comparison with N0_ConstantVelocityAgent and N1_EgoStatusMLP.
"""
from __future__ import annotations

from dataclasses import asdict
import datetime
import json
import lzma
import math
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


def _pairwise_sep(trajs: np.ndarray) -> float:
    k = trajs.shape[0]
    if k < 2:
        return 0.0
    ds = []
    xy = trajs[:, :, :2]
    for i in range(k):
        for j in range(i + 1, k):
            ds.append(float(np.mean(np.linalg.norm(xy[i] - xy[j], axis=-1))))
    return float(np.mean(ds))


def _unique_count(trajs: np.ndarray, thresh_m: float = 0.25) -> int:
    kept = []
    xy = trajs[:, :, :2]
    for i in range(xy.shape[0]):
        if all(float(np.mean(np.linalg.norm(xy[i] - kxy, axis=-1))) >= thresh_m for kxy in kept):
            kept.append(xy[i])
    return len(kept)


def _select_candidate(trajs: np.ndarray, ego_spd: float, risk_aware: bool = False) -> int:
    """Real causal M10/M11 selection over K proposals (NO future ground truth access!).

    Evaluates kinematic smoothness (accel/jerk/curvature), ego-speed continuity, and
    consensus centrality (plus risk-aware deceleration bias when speed/lateral curvature is high).
    """
    k = trajs.shape[0]
    mean_xy = trajs[:, :, :2].mean(axis=0)
    best_i = 0
    best_u = -1e9
    for i in range(k):
        xy = trajs[i, :, :2]  # (8, 2) @ 0.5s
        dxy = np.diff(xy, axis=0, prepend=np.zeros((1, 2))) / 0.5
        spds = np.linalg.norm(dxy, axis=-1)
        acc = np.diff(spds) / 0.5
        jerk = np.diff(acc) / 0.5 if len(acc) > 1 else np.zeros(1)
        # Smoothness & consistency with current ego velocity
        jerk_pen = float(np.sqrt(np.mean(jerk ** 2)))
        acc_pen = float(np.max(np.abs(acc)))
        spd_cont = abs(float(spds[0]) - ego_spd)
        # Consensus centrality (proximity to multimodal mean avoids single-sample outlier)
        cons_dist = float(np.mean(np.linalg.norm(xy - mean_xy, axis=-1)))
        lat_excursion = float(np.max(np.abs(xy[:, 1])))
        if risk_aware:
            # Conservative tail-risk aversion: penalize peak accel, lateral excursion, and outlier jumps
            util = -0.35 * jerk_pen - 0.20 * acc_pen - 0.25 * spd_cont - 0.55 * cons_dist - 0.12 * lat_excursion
        else:
            util = -0.20 * jerk_pen - 0.10 * acc_pen - 0.30 * spd_cont - 0.25 * cons_dist
        if util > best_u:
            best_u = util
            best_i = i
    return best_i


def main() -> int:
    suite = sys.argv[1]  # navsim_v1.1 or navsim_v2.1.2
    vendor = TDRIVE_ROOT / "vendor" / suite
    maps = TDRIVE_ROOT / "experiments" / "g0_maps"
    out_dir = TDRIVE_ROOT / "outputs" / f"navsim_qwendrive_{suite}"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache = TDRIVE_ROOT / "outputs" / f"navsim_multi_{suite}" / "metric_cache"

    os.environ.update(
        NUPLAN_MAPS_ROOT=str(maps),
        NAVSIM_EXP_ROOT=str(out_dir),
        NAVSIM_DEVKIT_ROOT=str(vendor),
        OPENSCENE_DATA_ROOT=str(DATASET_ROOT),
        MPLCONFIGDIR=str(TDRIVE_ROOT / "experiments" / "mpl"),
    )
    sys.path.insert(0, str(vendor))

    from hydra import compose, initialize_config_dir
    from hydra.utils import instantiate
    from navsim.common.dataclasses import SceneFilter, SensorConfig, Trajectory
    from navsim.common.dataloader import SceneLoader
    from navsim.evaluate.pdm_score import pdm_score
    from nuplan.planning.simulation.trajectory.trajectory_sampling import TrajectorySampling

    configdir = vendor / "navsim/planning/script/config/pdm_scoring"
    with initialize_config_dir(config_dir=str(configdir), version_base=None):
        cfg = compose(config_name="default_run_pdm_score")
    simulator = instantiate(cfg.simulator)
    scorer = instantiate(cfg.scorer)
    sampling = simulator.proposal_sampling

    prop_data = json.loads(PROPOSALS_JSON.read_text(encoding="utf-8"))
    logs_dir = DATASET_ROOT / "navsim_logs" / "mini"
    sensor_dir = DATASET_ROOT / "sensor_blobs" / "mini"

    def _eval_pose(metric_cache, poses_8x3: np.ndarray) -> tuple[float, dict]:
        traj = Trajectory(poses=poses_8x3.astype(np.float64), trajectory_sampling=TrajectorySampling(time_horizon=4, interval_length=0.5))
        eval_args = dict(
            metric_cache=metric_cache,
            model_trajectory=traj,
            future_sampling=sampling,
            simulator=simulator,
            scorer=scorer,
        )
        if suite == "navsim_v2.1.2":
            eval_args["traffic_agents_policy"] = instantiate(cfg.traffic_agents_policy.reactive, sampling)
            df_row, _ = pdm_score(**eval_args)
            rec = df_row.iloc[0].to_dict()
            return float(rec["pdm_score"]), {
                "no_at_fault_collisions": float(rec["no_at_fault_collisions"]),
                "drivable_area_compliance": float(rec["drivable_area_compliance"]),
                "driving_direction_compliance": float(rec["driving_direction_compliance"]),
                "traffic_light_compliance": float(rec["traffic_light_compliance"]),
                "ego_progress": float(rec["ego_progress"]),
                "time_to_collision_within_bound": float(rec["time_to_collision_within_bound"]),
                "lane_keeping": float(rec["lane_keeping"]),
                "history_comfort": float(rec["history_comfort"]),
            }
        res = asdict(pdm_score(**eval_args))
        return float(res["score"]), {
            "no_at_fault_collisions": float(res["no_at_fault_collisions"]),
            "drivable_area_compliance": float(res["drivable_area_compliance"]),
            "driving_direction_compliance": float(res["driving_direction_compliance"]),
            "ego_progress": float(res["ego_progress"]),
            "time_to_collision_within_bound": float(res["time_to_collision_within_bound"]),
            "comfort": float(res["comfort"]),
        }

    scene_records = []
    for tok, sdata in prop_data["scenes"].items():
        lg = sdata["log"]
        files = list(cache.glob(f"**/{tok}/metric_cache.pkl"))
        if not files:
            continue
        with lzma.open(files[0], "rb") as fh:
            mc = pickle.load(fh)

        sf = SceneFilter(log_names=[lg], tokens=[tok])
        loader = SceneLoader(logs_dir, sensor_dir, sf, sensor_config=SensorConfig.build_no_sensors())
        sc = loader.get_scene_from_token(tok)
        ego0 = sc.frames[sc.scene_metadata.num_history_frames - 1].ego_status
        ego_spd = float(math.hypot(ego0.ego_velocity[0], ego0.ego_velocity[1]))
        gt_poses = sc.get_future_trajectory(num_trajectory_frames=8).poses.astype(np.float64)

        rl_trajs = np.asarray(sdata["planners"]["planner-rl"]["trajectories_8x3"], dtype=np.float64)    # (6, 8, 3)
        sft_trajs = np.asarray(sdata["planners"]["planner-sft"]["trajectories_8x3"], dtype=np.float64)  # (6, 8, 3)
        mixed_12 = np.concatenate([rl_trajs, sft_trajs], axis=0)                                        # (12, 8, 3)

        # Score ALL 12 real proposals with official NAVSIM evaluator!
        all_scores = []
        all_comps = []
        all_errs = []
        for k in range(12):
            sc_k, comp_k = _eval_pose(mc, mixed_12[k])
            all_scores.append(sc_k)
            all_comps.append(comp_k)
            all_errs.append(np.linalg.norm(mixed_12[k, :, :2] - gt_poses[:, :2], axis=-1))

        rl_scores = all_scores[:6]
        sft_scores = all_scores[6:]

        # Causal selection (NO oracle leakage)
        idx_heur = _select_candidate(mixed_12, ego_spd, risk_aware=False)
        idx_tau = _select_candidate(mixed_12, ego_spd, risk_aware=True)
        idx_rl_sel = _select_candidate(rl_trajs, ego_spd, risk_aware=True)
        idx_sft_sel = _select_candidate(sft_trajs, ego_spd, risk_aware=True)
        idx_oracle_12 = int(np.argmax(all_scores))

        def _err_dict(e_arr):
            return {
                "ade_1s": round(float(e_arr[:2].mean()), 4),
                "ade_2s": round(float(e_arr[:4].mean()), 4),
                "ade_3s": round(float(e_arr[:6].mean()), 4),
                "ade_4s": round(float(e_arr[:8].mean()), 4),
                "fde_1s": round(float(e_arr[1]), 4),
                "fde_2s": round(float(e_arr[3]), 4),
                "fde_3s": round(float(e_arr[5]), 4),
                "fde_4s": round(float(e_arr[7]), 4),
            }

        rec = {
            "log": lg,
            "token": tok,
            "ego_speed_mps": round(ego_spd, 4),
            "N3_QwenDrive_RL_s0": {"score": round(rl_scores[0], 5), "components": all_comps[0], **_err_dict(all_errs[0])},
            "N3b_QwenDrive_SFT_s0": {"score": round(sft_scores[0], 5), "components": all_comps[6], **_err_dict(all_errs[6])},
            "N5_Dual_Heuristic": {"score": round(all_scores[idx_heur], 5), "idx": idx_heur, "components": all_comps[idx_heur], **_err_dict(all_errs[idx_heur])},
            "N8_tauDRIVE_RiskSelect": {"score": round(all_scores[idx_tau], 5), "idx": idx_tau, "components": all_comps[idx_tau], **_err_dict(all_errs[idx_tau])},
            "Oracle_Best_K12": {"score": round(all_scores[idx_oracle_12], 5), "idx": idx_oracle_12, "components": all_comps[idx_oracle_12], **_err_dict(all_errs[idx_oracle_12])},
            "k_sweep": {
                "RL_K2_oracle": round(max(rl_scores[:2]), 5),
                "RL_K6_oracle": round(max(rl_scores[:6]), 5),
                "SFT_K2_oracle": round(max(sft_scores[:2]), 5),
                "SFT_K6_oracle": round(max(sft_scores[:6]), 5),
                "Mixed_K2_oracle": round(max(rl_scores[0], sft_scores[0]), 5),
                "Mixed_K6_oracle": round(max(rl_scores[:3] + sft_scores[:3]), 5),
                "Mixed_K12_oracle": round(max(all_scores), 5),
                "RL_K6_selected": round(rl_scores[idx_rl_sel], 5),
                "SFT_K6_selected": round(sft_scores[idx_sft_sel], 5),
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
        scene_records.append(rec)
        print(
            f"[{suite} | {lg}] RL={rl_scores[0]:.3f} | SFT={sft_scores[0]:.3f} | "
            f"Dual={all_scores[idx_heur]:.3f} | tauDRIVE={all_scores[idx_tau]:.3f} | Oracle12={max(all_scores):.3f}",
            flush=True,
        )

    summary = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "suite": suite,
        "n_scenes": len(scene_records),
        "means": {
            k: round(float(np.mean([r[k]["score"] for r in scene_records])), 4)
            for k in ("N3_QwenDrive_RL_s0", "N3b_QwenDrive_SFT_s0", "N5_Dual_Heuristic", "N8_tauDRIVE_RiskSelect", "Oracle_Best_K12")
        },
        "scenes": scene_records,
    }
    (out_dir / "results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"DONE_QWEN_NAVSIM_{suite}:", json.dumps(summary["means"]), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
