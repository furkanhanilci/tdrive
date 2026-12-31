"""Train and evaluate real N1_EgoStatusMLP on official NAVSIM v1.1 and v2.1.2 (all 62 mini logs).

Reuses the precomputed official metric_cache from outputs/navsim_multi_{suite}/metric_cache
for bit-exact protocol matching with N0_ConstantVelocityAgent.
Strictly honors configs/split_manifest.json (train=35, cal=8, val=7, test=12).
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
import torch
import torch.nn as nn

warnings.filterwarnings("ignore")

TDRIVE_ROOT = Path(__file__).resolve().parents[1]
DATASET_ROOT = Path(_paths["dataset_root"])
SPLIT_MANIFEST = json.loads((TDRIVE_ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))


class EgoStatusMLPNet(nn.Module):
    def __init__(self, in_dim: int = 8, hidden: int = 256, out_steps: int = 8) -> None:
        super().__init__()
        self.out_steps = out_steps
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden),
            nn.ReLU(),
            nn.Linear(hidden, hidden),
            nn.ReLU(),
            nn.Linear(hidden, out_steps * 3),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).view(-1, self.out_steps, 3)


def _ego_vec(ego_status) -> np.ndarray:
    vel = np.asarray(ego_status.ego_velocity, dtype=np.float32).reshape(2)
    acc = np.asarray(ego_status.ego_acceleration, dtype=np.float32).reshape(2)
    cmd = np.asarray(ego_status.driving_command, dtype=np.float32).reshape(-1)
    if cmd.size < 4:
        cmd = np.pad(cmd, (0, 4 - cmd.size))
    return np.concatenate([vel, acc, cmd[:4]]).astype(np.float32)


def _bootstrap_ci(vals: list[float], n_boot: int = 2000, seed: int = 42) -> list[float]:
    arr = np.asarray(vals, dtype=float)
    if len(arr) == 0:
        return [float("nan"), float("nan")]
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    return [round(float(np.percentile(means, 2.5)), 4), round(float(np.percentile(means, 97.5)), 4)]


def main() -> int:
    suite = sys.argv[1]  # navsim_v1.1 or navsim_v2.1.2
    vendor = TDRIVE_ROOT / "vendor" / suite
    maps = TDRIVE_ROOT / "experiments" / "g0_maps"
    out_dir = TDRIVE_ROOT / "outputs" / f"navsim_n1_{suite}"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache = TDRIVE_ROOT / "outputs" / f"navsim_multi_{suite}" / "metric_cache"
    ckpt_path = TDRIVE_ROOT / "outputs" / "n1_egostatus_mlp.pt"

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

    split_of = {entry["log"]: entry["split"] for entry in SPLIT_MANIFEST["navsim_mini"]["logs"]}
    train_logs = {lg for lg, sp in split_of.items() if sp == "train"}
    val_logs = {lg for lg, sp in split_of.items() if sp == "validation"}
    all_logs = sorted(split_of.keys())
    logs_dir = DATASET_ROOT / "navsim_logs" / "mini"
    sensor_dir = DATASET_ROOT / "sensor_blobs" / "mini"

    # Step 1: Train EgoStatusMLP strictly on train_logs, early-stop on val_logs
    if not ckpt_path.exists():
        from taudrive.contracts.env_config import require_session_disjoint
        require_session_disjoint(SPLIT_MANIFEST["navsim_mini"]["logs"])
        print("[N1] Collecting real NAVSIM train/val ego-status pairs...", flush=True)
        X_tr, Y_tr, X_va, Y_va = [], [], [], []
        for lg in sorted(train_logs | val_logs):
            sf = SceneFilter(log_names=[lg], max_scenes=40)
            loader = SceneLoader(logs_dir, sensor_dir, sf, sensor_config=SensorConfig.build_no_sensors())
            for tok in loader.tokens:
                sc = loader.get_scene_from_token(tok)
                ego0 = sc.frames[sc.scene_metadata.num_history_frames - 1].ego_status
                gt = sc.get_future_trajectory(num_trajectory_frames=8).poses.astype(np.float32)
                if lg in train_logs:
                    X_tr.append(_ego_vec(ego0))
                    Y_tr.append(gt)
                else:
                    X_va.append(_ego_vec(ego0))
                    Y_va.append(gt)

        X_tr_t = torch.from_numpy(np.stack(X_tr))
        Y_tr_t = torch.from_numpy(np.stack(Y_tr))
        X_va_t = torch.from_numpy(np.stack(X_va))
        Y_va_t = torch.from_numpy(np.stack(Y_va))
        mean = X_tr_t.mean(dim=0)
        std = X_tr_t.std(dim=0).clamp(min=1e-4)
        X_tr_n = (X_tr_t - mean) / std
        X_va_n = (X_va_t - mean) / std

        torch.manual_seed(42)
        model = EgoStatusMLPNet(in_dim=8, hidden=256, out_steps=8)
        opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
        best_val = 1e9
        best_state = None
        for epoch in range(300):
            model.train()
            loss = nn.functional.l1_loss(model(X_tr_n), Y_tr_t)
            opt.zero_grad()
            loss.backward()
            opt.step()
            if (epoch + 1) % 20 == 0:
                model.eval()
                with torch.no_grad():
                    vloss = float(nn.functional.l1_loss(model(X_va_n), Y_va_t).item())
                if vloss < best_val:
                    best_val = vloss
                    best_state = {k: v.clone() for k, v in model.state_dict().items()}
        model.load_state_dict(best_state)
        torch.save(
            {
                "state_dict": model.state_dict(),
                "mean": mean,
                "std": std,
                "n_train_scenes": len(X_tr),
                "n_val_scenes": len(X_va),
                "best_val_l1_m": round(best_val, 4),
            },
            ckpt_path,
        )
        print(f"[N1] Trained on {len(X_tr)} train scenes, {len(X_va)} val scenes, best val L1={best_val:.4f}m", flush=True)

    ckpt = torch.load(ckpt_path, map_location="cpu")
    model = EgoStatusMLPNet(in_dim=8, hidden=256, out_steps=8)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    mean_t = ckpt["mean"]
    std_t = ckpt["std"]

    # Step 2: Evaluate across exact same 62 tokens cached by N0
    n0_res = json.loads((TDRIVE_ROOT / "outputs" / f"navsim_multi_{suite}" / "results.json").read_text(encoding="utf-8"))
    per_log = []
    for idx, n0_row in enumerate(n0_res["rows"]):
        if n0_row.get("status") != "ok":
            continue
        lg = n0_row["log"]
        tok = n0_row["token"]
        sf = SceneFilter(log_names=[lg], tokens=[tok])
        loader = SceneLoader(logs_dir, sensor_dir, sf, sensor_config=SensorConfig.build_no_sensors())
        sc = loader.get_scene_from_token(tok)
        ego0 = sc.frames[sc.scene_metadata.num_history_frames - 1].ego_status
        x = torch.from_numpy(_ego_vec(ego0))
        with torch.no_grad():
            poses = model(((x - mean_t) / std_t).unsqueeze(0)).squeeze(0).numpy().astype(np.float64)

        gt_poses = sc.get_future_trajectory(num_trajectory_frames=8).poses.astype(np.float64)
        errs = np.linalg.norm(poses[:, :2] - gt_poses[:, :2], axis=-1)

        files = list(cache.glob(f"**/{tok}/metric_cache.pkl"))
        if not files:
            continue
        with lzma.open(files[0], "rb") as fh:
            metric_cache = pickle.load(fh)

        traj = Trajectory(poses=poses, trajectory_sampling=TrajectorySampling(time_horizon=4, interval_length=0.5))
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

        per_log.append({
            "log": lg,
            "token": tok,
            "split": split_of[lg],
            "status": "ok",
            "score": round(score, 5),
            "init_speed_mps": round(float(math.hypot(ego0.ego_velocity[0], ego0.ego_velocity[1])), 4),
            "pred_disp_m": round(float(math.hypot(poses[-1, 0], poses[-1, 1])), 4),
            "gt_disp_m": round(float(math.hypot(gt_poses[-1, 0], gt_poses[-1, 1])), 4),
            "tags": n0_row.get("tags", []),
            "ade_1s": round(float(errs[:2].mean()), 4),
            "ade_2s": round(float(errs[:4].mean()), 4),
            "ade_3s": round(float(errs[:6].mean()), 4),
            "ade_4s": round(float(errs[:8].mean()), 4),
            "fde_1s": round(float(errs[1]), 4),
            "fde_2s": round(float(errs[3]), 4),
            "fde_3s": round(float(errs[5]), 4),
            "fde_4s": round(float(errs[7]), 4),
            "components": comps,
        })

    scores = [r["score"] for r in per_log]
    test_scores = [r["score"] for r in per_log if r["split"] == "test"]
    summary = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "suite": suite,
        "method": "N1_EgoStatusMLP",
        "n_evaluated": len(per_log),
        "mean": round(float(np.mean(scores)), 4),
        "ci95": _bootstrap_ci(scores),
        "test_n": len(test_scores),
        "test_mean": round(float(np.mean(test_scores)), 4),
        "test_ci95": _bootstrap_ci(test_scores),
        "ade_4s_mean": round(float(np.mean([r["ade_4s"] for r in per_log])), 4),
        "fde_4s_mean": round(float(np.mean([r["fde_4s"] for r in per_log])), 4),
        "rows": per_log,
    }
    (out_dir / "results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"DONE N1 {suite}: n={len(per_log)} mean={summary['mean']:.4f} 95%CI={summary['ci95']} test={summary['test_mean']:.4f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
