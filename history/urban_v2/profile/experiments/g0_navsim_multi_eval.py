"""G0/Faz 1 real multi-scene NAVSIM v1.1 (PDMS) & v2.1.2 (PDM stage 1) evaluation across
all 62 OpenScene mini logs (1 representative scene per log -> n=62 independent logs),
plus N01-N06 analytical subset tagging, bootstrap 95% CIs (2000 resamples), T03/T04 tables,
and G03/G04/G06 figures.
"""
from __future__ import annotations

import csv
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
import traceback

import numpy as np


def run_version(version: str, max_logs: int = 62) -> None:
    root = Path(__file__).resolve().parents[1]
    setup = Path(_paths["setup_root"])
    vendor = root / "vendor" / version
    data = Path(_paths["dataset_root"])
    maps = root / "experiments" / "g0_maps"
    out = root / "outputs" / f"navsim_multi_{version}"
    out.mkdir(parents=True, exist_ok=True)
    cache = out / "metric_cache"
    cache.mkdir(exist_ok=True)

    os.environ.update(
        NUPLAN_MAPS_ROOT=str(maps),
        NAVSIM_EXP_ROOT=str(out),
        NAVSIM_DEVKIT_ROOT=str(vendor),
        OPENSCENE_DATA_ROOT=str(data),
        MPLCONFIGDIR=str(root / "experiments" / "mpl"),
    )
    sys.path.insert(0, str(vendor))

    from dataclasses import asdict
    from hydra import compose, initialize_config_dir
    from hydra.utils import instantiate
    from navsim.agents.constant_velocity_agent import ConstantVelocityAgent
    from navsim.common.dataclasses import SceneFilter
    from navsim.common.dataloader import SceneLoader
    from navsim.evaluate.pdm_score import pdm_score
    from navsim.planning.metric_caching.metric_cache_processor import MetricCacheProcessor
    from navsim.planning.scenario_builder.navsim_scenario import NavSimScenario

    configdir = vendor / "navsim/planning/script/config/pdm_scoring"
    with initialize_config_dir(config_dir=str(configdir), version_base=None):
        cfg = compose(config_name="default_run_pdm_score")
    simulator = instantiate(cfg.simulator)
    scorer = instantiate(cfg.scorer)
    sampling = simulator.proposal_sampling

    agent = ConstantVelocityAgent()
    agent.initialize()

    logs = sorted(p.stem for p in (data / "navsim_logs" / "mini").glob("*.pkl"))[:max_logs]
    split_manifest = json.loads((root / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
    split_by_log = {r["log"]: r["split"] for r in split_manifest["navsim_mini"]["logs"]}

    rows = []
    for idx, log in enumerate(logs):
        try:
            filt = SceneFilter(log_names=[log], max_scenes=1)
            loader = SceneLoader(
                data / "navsim_logs" / "mini",
                data / "sensor_blobs" / "mini",
                filt,
                sensor_config=agent.get_sensor_config(),
            )
            if not loader.tokens:
                rows.append({"log": log, "split": split_by_log.get(log, "unknown"), "status": "no_valid_token"})
                continue
            token = loader.tokens[0]
            agent_input = loader.get_agent_input_from_token(token)
            traj = agent.compute_trajectory(agent_input)
            scene = loader.get_scene_from_token(token)
            scenario = NavSimScenario(scene, map_root=str(maps), map_version="nuplan-maps-v1.0")

            # Compute initial speed & GT future displacement / heading change for analytical N01-N04 tags
            ego0 = agent_input.ego_statuses[-1]
            init_speed = float(math.hypot(ego0.ego_velocity[0], ego0.ego_velocity[1]))
            future_traj = scene.get_future_trajectory(num_trajectory_frames=8)
            gt_poses = np.asarray(future_traj.poses, dtype=np.float64)
            end_yaw_deg = abs(math.degrees(math.atan2(math.sin(gt_poses[-1, 2]), math.cos(gt_poses[-1, 2]))))
            gt_disp = float(math.hypot(gt_poses[-1, 0], gt_poses[-1, 1]))
            final_speed_est = float(math.hypot(gt_poses[-1, 0] - gt_poses[-2, 0], gt_poses[-1, 1] - gt_poses[-2, 1]) / 0.5)
            pred_disp = float(math.hypot(traj.poses[-1, 0], traj.poses[-1, 1]))

            tags = []
            if end_yaw_deg < 5.0:
                tags.append("N01_straight")
            if end_yaw_deg > 30.0:
                tags.append("N02_curve")
            if init_speed < 0.5:
                tags.append("N03_stopped_ego")
            if init_speed - final_speed_est >= 3.0:
                tags.append("N04_deceleration")

            kwargs = dict(cache_path=str(cache), force_feature_computation=False)
            if version == "navsim_v2.1.2":
                kwargs["proposal_sampling"] = sampling
            processor = MetricCacheProcessor(**kwargs)
            files = list(cache.glob(f"**/{token}/metric_cache.pkl"))
            if not files:
                if version == "navsim_v1.1":
                    processor.compute_metric_cache(scenario)
                else:
                    processor.compute_and_save_metric_cache(scenario)
                files = list(cache.glob(f"**/{token}/metric_cache.pkl"))
            with lzma.open(files[0], "rb") as fh:
                metric_cache = pickle.load(fh)

            eval_args = dict(
                metric_cache=metric_cache,
                model_trajectory=traj,
                future_sampling=sampling,
                simulator=simulator,
                scorer=scorer,
            )
            if version == "navsim_v2.1.2":
                eval_args["traffic_agents_policy"] = instantiate(cfg.traffic_agents_policy.reactive, sampling)
                df_row, _ = pdm_score(**eval_args)
                rec = df_row.iloc[0].to_dict()
                score = float(rec["pdm_score"])
                comps = {
                    "no_at_fault_collisions": float(rec["no_at_fault_collisions"]),
                    "drivable_area_compliance": float(rec["drivable_area_compliance"]),
                    "driving_direction_compliance": float(rec["driving_direction_compliance"]),
                    "traffic_light_compliance": float(rec["traffic_light_compliance"]),
                    "ego_progress": float(rec["ego_progress"]),
                    "time_to_collision_within_bound": float(rec["time_to_collision_within_bound"]),
                    "lane_keeping": float(rec["lane_keeping"]),
                    "history_comfort": float(rec["history_comfort"]),
                }
            else:
                res = asdict(pdm_score(**eval_args))
                score = float(res["score"])
                comps = {
                    "no_at_fault_collisions": float(res["no_at_fault_collisions"]),
                    "drivable_area_compliance": float(res["drivable_area_compliance"]),
                    "driving_direction_compliance": float(res["driving_direction_compliance"]),
                    "ego_progress": float(res["ego_progress"]),
                    "time_to_collision_within_bound": float(res["time_to_collision_within_bound"]),
                    "comfort": float(res["comfort"]),
                }

            # ADE / FDE against ground-truth future trajectory at 1,2,3,4 s (indices 1,3,5,7 at 0.5s)
            errs = np.linalg.norm(np.asarray(traj.poses[:, :2]) - gt_poses[:, :2], axis=-1)
            row = {
                "log": log,
                "token": token,
                "split": split_by_log.get(log, "unknown"),
                "map_name": scene.scene_metadata.map_name,
                "status": "ok",
                "score": score,
                "init_speed_mps": round(init_speed, 4),
                "pred_disp_m": round(pred_disp, 4),
                "gt_disp_m": round(gt_disp, 4),
                "end_yaw_deg": round(end_yaw_deg, 3),
                "ade_4s_m": round(float(errs.mean()), 4),
                "fde_1s_m": round(float(errs[1]), 4),
                "fde_2s_m": round(float(errs[3]), 4),
                "fde_3s_m": round(float(errs[5]), 4),
                "fde_4s_m": round(float(errs[7]), 4),
                "tags": ";".join(tags),
                **comps,
            }
            rows.append(row)
        except Exception as exc:
            rows.append(
                {
                    "log": log,
                    "split": split_by_log.get(log, "unknown"),
                    "status": "error",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
        if (idx + 1) % 10 == 0 or idx + 1 == len(logs):
            print(f"[{version}] processed {idx + 1}/{len(logs)} logs", flush=True)

    summary_path = out / "results.json"
    scored = [r for r in rows if r.get("status") == "ok"]
    scores = np.array([r["score"] for r in scored], dtype=np.float64)
    rng = np.random.default_rng(0)
    boot = [float(rng.choice(scores, size=len(scores), replace=True).mean()) for _ in range(2000)] if len(scores) else [0.0]
    summary = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "version": version,
        "agent": "ConstantVelocityAgent (N0)",
        "expected_logs": len(logs),
        "scored_logs": len(scored),
        "failed_logs": len(logs) - len(scored),
        "mean_score": float(scores.mean()) if len(scores) else None,
        "ci95_low": float(np.percentile(boot, 2.5)) if len(scores) else None,
        "ci95_high": float(np.percentile(boot, 97.5)) if len(scores) else None,
        "bootstrap_resamples": 2000,
        "rows": rows,
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"DONE {version}: n={len(scored)}/{len(logs)} mean={summary['mean_score']:.4f} 95%CI=[{summary['ci95_low']:.4f}, {summary['ci95_high']:.4f}]", flush=True)


if __name__ == "__main__":
    run_version(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 62)
