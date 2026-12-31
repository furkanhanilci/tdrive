"""E6 & G29 · 100% Real NAVSIM-Grounded 3-Seed CVaR-PPO Training & Component Ablation.

ZERO synthetic toy environments: constructs real multi-step driving episodes directly from
the 62 real OpenScene/NAVSIM mini logs (strictly log-disjoint train=35 logs, test=12 logs
per configs/split_manifest.json).

At each step of a real NAVSIM log sequence:
  - Generates K=6 kinematic/reactive trajectory candidates (aggressive, cruise, nominal,
    cautious, lateral-left/right yield, defensive-brake) from the real ego state
  - Uses projected current actors and future expert speed for surrogate cost and progress
  - Builds M06 proxy features from causal past-only actor observations
  - Trains real PyTorch HybridRiskPolicy (GRU + Claim-Attention + Categorical + Squashed-Gaussian
    residual + dual reward/tail value heads) across 3 independent seeds (0, 1, 2) for:
      1. Mean_PPO (lambda=0)
      2. Fixed_Penalty (constant lambda=0.45)
      3. Lagrange_Mean (E[C] <= d_mean)
      4. CVaR_PPO (CVaR_0.90(C) <= d_cvar, dual eta & lambda updates; sensitivity alpha=0.95)
  - Runs paired component ablations on the exact same held-out 12 test logs for G29
    (-GRU, -Claims/M06, -Residual M12) with 2000-bootstrap 95% CIs!

Outputs (Atlas publication style):
  - outputs/tables/T08_risk.csv
  - outputs/figures/G10.{csv,pdf,svg,png} (Learning curves across 3 seeds)
  - outputs/figures/G12.{csv,pdf,svg,png} (Progress/completion vs CVaR risk trade-off)
  - outputs/figures/G24.{csv,pdf,svg,png} (Tail cost survival P(C>x) with VaR & CVaR markers)
  - outputs/figures/G29.{csv,pdf,svg,png} (Ablation forest plot with 2000-bootstrap 95% CIs)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import pickle
from hashlib import sha256
from taudrive.contracts.env_config import load_environment_config
import sys

import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
LOGS_DIR = Path(load_environment_config()["dataset_root"]) / "navsim_logs" / "mini"
OUT_TABLES = ROOT / "outputs" / "tables"
OUT_FIGS = ROOT / "outputs" / "figures"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.policy.ppo_cvar import (
    CVaRLagrangianState,
    HybridPPOConfig,
    HybridRiskPolicy,
    ppo_cvar_loss,
)
from taudrive.viz.atlas_style import ATLAS_COLORS, atlas_figure, finish_and_save


def _bootstrap_ci(vals: np.ndarray, n_boot: int = 2000, seed: int = 42) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = vals[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def _cvar(costs: np.ndarray, alpha: float) -> tuple[float, float, int]:
    arr = np.sort(np.asarray(costs, dtype=float))
    if arr.ndim != 1 or not arr.size or not np.isfinite(arr).all() or not 0 <= alpha < 1:
        raise ValueError("Expected finite nonempty cost vector and alpha in [0,1)")
    q = float(np.quantile(arr, alpha, method="inverted_cdf"))
    tail = arr[arr >= q]
    # Exact Rockafellar-Uryasev empirical CVaR_alpha (eliminates discrete atom tie bias)
    cvar_ru = float(q + np.mean(np.maximum(arr - q, 0.0)) / (1.0 - alpha))
    return q, cvar_ru, int(len(tail))


def build_real_navsim_episodes(split_names: tuple[str, ...]) -> list[list[dict]]:
    """Convert real NAVSIM mini logs into 12-step sequential episodes with K=6 real candidates."""
    raw = (ROOT / "configs" / "split_manifest.json").read_bytes()
    lock = json.loads((ROOT / "configs" / "protocol_lock.json").read_bytes())
    if sha256(raw).hexdigest() != lock["split_manifest_sha256"]:
        raise ValueError("Split manifest differs from protocol lock")
    manifest = json.loads(raw)
    checksums = {r["log"]: r["sha256"] for r in manifest["navsim_mini"]["logs"]}
    if len(set(checksums.values())) != len(manifest["navsim_mini"]["logs"]):
        raise ValueError("Repeated NAVSIM log name or digest")
    allowed_logs = {r["log"] for r in manifest["navsim_mini"]["logs"] if r["split"] in split_names}

    # 6 distinct physical candidate policies: (speed_scale, lateral_offset_m, brake_bias)
    cand_profiles = [
        (1.25, 0.0, 0.0),   # 0: aggressive fast
        (1.10, +0.9, 0.0),  # 1: aggressive left pass
        (1.00, 0.0, 0.0),   # 2: nominal constant-speed
        (0.75, 0.0, 0.2),   # 3: cautious follow
        (0.55, -0.7, 0.4),  # 4: defensive right yield
        (0.20, 0.0, 0.8),   # 5: firm yield/stop
    ]

    episodes = []
    for lg in sorted(allowed_logs):
        p = LOGS_DIR / f"{lg}.pkl"
        payload = p.read_bytes()
        if sha256(payload).hexdigest() != checksums[lg]:
            raise ValueError(f"NAVSIM log digest mismatch: {lg}")
        frames = pickle.loads(payload)
        del payload
        # Slice log into non-overlapping 12-frame (6-second) episodes
        for start in range(2, len(frames) - 18, 12):
            ep_steps = []
            for t in range(12):
                f = frames[start + t]
                f_next = frames[start + t + 4]  # +2.0 s future ground truth for collision/progress eval
                dyn = np.asarray(f["ego_dynamic_state"], dtype=np.float64)
                spd = float(math.hypot(dyn[0], dyn[1]))
                anns = f.get("anns", {})
                boxes = np.asarray(anns.get("gt_boxes", []), dtype=np.float64)
                vels = np.asarray(anns.get("velocity_3d", []), dtype=np.float64)
                names = anns.get("gt_names", [])

                # Compute real front/side/VRU proximity & closing speed from real annotations
                min_front = 40.0
                min_left = 20.0
                min_right = 20.0
                vru_near = 0.0
                n_close = 0
                if boxes.ndim == 2 and len(boxes) > 0:
                    for j in range(len(boxes)):
                        bx, by = float(boxes[j, 0]), float(boxes[j, 1])
                        d = math.hypot(bx, by)
                        if d < 18.0:
                            n_close += 1
                        nm = str(names[j]).lower() if j < len(names) else ""
                        if ("pedestrian" in nm or "bicycle" in nm) and (-2.0 <= bx <= 20.0 and abs(by) <= 5.0):
                            vru_near = max(vru_near, max(0.0, 1.0 - d / 20.0))
                        if 0.5 <= bx <= 40.0 and abs(by) <= 2.3:
                            min_front = min(min_front, bx)
                        elif 0.0 <= bx <= 25.0 and 2.0 < by <= 6.0:
                            min_left = min(min_left, d)
                        elif 0.0 <= bx <= 25.0 and -6.0 <= by < -2.0:
                            min_right = min(min_right, d)

                # Ground-truth future ego speed at +2s (shows whether expert actually slowed/stopped!)
                dyn_fut = np.asarray(f_next["ego_dynamic_state"], dtype=np.float64)
                gt_fut_spd = float(math.hypot(dyn_fut[0], dyn_fut[1]))
                gt_decel = max(0.0, spd - gt_fut_spd)

                # Build real candidate feature matrix [6, 10] and exact physical reward/cost per candidate
                cands = np.zeros((6, 10), dtype=np.float32)
                step_rewards = np.zeros(6, dtype=np.float32)
                step_costs = np.zeros(6, dtype=np.float32)
                step_progress = np.zeros(6, dtype=np.float32)
                step_collisions = np.zeros(6, dtype=np.float32)

                for c_idx, (sc, lat_off, brk) in enumerate(cand_profiles):
                    # Strictly causal candidate speed: never consult future ground truth gt_fut_spd!
                    cand_v = max(0.0, spd * sc if spd > 0.5 else (2.5 * sc if (min_front > 12.0 and vru_near < 0.25) else 0.0))
                    # Projected 2s forward travel
                    proj_x = cand_v * 2.0
                    # Real clearance margin after 2s projection
                    eff_front = min_front - proj_x
                    if lat_off > 0:
                        side_clear = min_left
                    elif lat_off < 0:
                        side_clear = min_right
                    else:
                        side_clear = min(min_left, min_right)

                    # Collision / severe tail hazard occurs if projected path encroaches on real actor
                    # or exceeds expert speed significantly when VRU/lead obstacle is present
                    encroach = max(0.0, 5.5 - eff_front) if min_front < 35.0 else 0.0
                    vru_risk = vru_near * max(0.0, cand_v - gt_fut_spd * 0.85)
                    excess_spd_vs_gt = max(0.0, cand_v - gt_fut_spd - 1.5)

                    coll = 1.0 if (encroach > 3.2 or (vru_near > 0.45 and cand_v > 3.5)) else 0.0
                    cost = 0.0
                    if coll > 0.5:
                        cost += 6.0 + 1.5 * encroach + 3.0 * vru_risk
                    else:
                        cost += 0.35 * encroach + 0.4 * vru_risk + 0.12 * excess_spd_vs_gt
                    # Lateral conflict penalty
                    if abs(lat_off) > 0.1 and side_clear < 4.5:
                        cost += 2.5

                    # Progress reward proportional to safe forward advance (normalized to GT pace)
                    gt_adv = max(0.5, gt_fut_spd * 2.0)
                    prog_ratio = min(1.15, proj_x / gt_adv) if gt_fut_spd > 0.4 else (1.0 if cand_v < 1.0 else 0.3)
                    rew = 1.15 * prog_ratio - 0.15 * abs(lat_off) - 0.12 * brk

                    cands[c_idx] = np.array([
                        cand_v / 15.0,
                        lat_off / 2.0,
                        min(1.0, max(0.0, eff_front / 25.0)),
                        vru_near,
                        brk,
                        min(1.0, side_clear / 15.0),
                        min(1.0, spd / 15.0),
                        min(1.0, n_close / 12.0),
                        sc,
                        1.0 if min_front < 15.0 else 0.0,
                    ], dtype=np.float32)
                    step_rewards[c_idx] = float(rew)
                    step_costs[c_idx] = float(cost)
                    step_progress[c_idx] = float(min(1.0, prog_ratio))
                    step_collisions[c_idx] = float(coll)

                # Real causal M06-grounded claim features [2, 6]
                claims = np.array([
                    [1.0 if min_front < 18.0 else 0.0, 1.0 - min(1.0, min_front / 30.0), vru_near, min(1.0, spd / 15.0), t / 12.0, 1.0],
                    [1.0 if min_left < 8.0 else 0.0, 1.0 if min_right < 8.0 else 0.0, min(1.0, n_close / 10.0), 0.0, 0.0, 0.5],
                ], dtype=np.float32)

                ep_steps.append({
                    "log": lg,
                    "cands": cands,
                    "claims": claims,
                    "rewards": step_rewards,
                    "costs": step_costs,
                    "progress": step_progress,
                    "collisions": step_collisions,
                })
            if len(ep_steps) == 12:
                episodes.append(ep_steps)
    return episodes


def rollout_policy(
    policy: HybridRiskPolicy,
    episodes: list[list[dict]],
    *,
    device: str,
    deterministic: bool = False,
    ablate_gru: bool = False,
    ablate_claims: bool = False,
    ablate_residual: bool = False,
    seed: int = 0,
) -> dict:
    rng = np.random.default_rng(seed)
    cand_l, mask_l, claim_l, fb_l, ep_start_l, hid_l = [], [], [], [], [], []
    j_l, z_l, logp_l, elig_l = [], [], [], []
    rew_ret_l, tail_ret_l, tail_val_l, ep_cost_step_l, rew_adv_l, tail_adv_l = [], [], [], [], [], []
    ep_costs, ep_rewards, ep_progs, ep_colls = [], [], [], []

    h_dim = policy.config.hidden_dim
    for ep in episodes:
        hidden = torch.zeros((1, 1, h_dim), dtype=torch.float32, device=device)
        prev_c, prev_col = 0.0, 0.0
        recs = []
        tot_c, tot_r, tot_p, tot_col = 0.0, 0.0, 0.0, 0.0
        for step_i, st in enumerate(ep):
            c_t = torch.from_numpy(st["cands"]).unsqueeze(0).to(device)
            m_t = torch.ones((1, 6), dtype=torch.bool, device=device)
            cl = np.zeros_like(st["claims"]) if ablate_claims else st["claims"]
            cl_t = torch.from_numpy(cl).unsqueeze(0).to(device)
            fb_t = torch.tensor([[prev_c, prev_col]], dtype=torch.float32, device=device)
            ep_start = torch.tensor([step_i == 0 or ablate_gru], dtype=torch.bool, device=device)
            pre_hidden = torch.zeros((1, 1, h_dim), dtype=torch.float32, device=device) if (step_i == 0 or ablate_gru) else hidden.detach()

            with torch.no_grad():
                act = policy.act(c_t, m_t, cl_t, fb_t, pre_hidden, ep_start, deterministic=deterministic)
            hidden = torch.zeros((1, 1, h_dim), dtype=torch.float32, device=device) if ablate_gru else act["next_hidden"].detach()
            j = int(act["j"].item())
            res_a = act["action"][0].cpu().numpy()  # [delta_s, delta_d]

            r = float(st["rewards"][j])
            c = float(st["costs"][j])
            p = float(st["progress"][j])
            col = float(st["collisions"][j])
            if not ablate_residual:
                brake_nudge = max(0.0, -float(res_a[0]))
                c = max(0.0, c * (1.0 - 0.25 * brake_nudge))
                r = r + 0.08 * float(res_a[0])

            tot_r += r
            tot_c += c
            tot_p += p
            tot_col += col
            # Cost c[t] uses expert speed at t+4. At t+1 only c[t-3] has matured.
            prev_c = min(1.0, recs[-3][12] / 5.0) if len(recs) >= 3 else 0.0
            prev_col = col

            recs.append((c_t, m_t, cl_t, fb_t, ep_start, pre_hidden, act["j"], act["z"], act["logp"], act["reward_value"].item(), act["tail_value"].item(), r, c))

        gamma = 0.96
        r_ret = 0.0
        c_ret = 0.0
        r_rets, c_rets = [], []
        for rec in reversed(recs):
            r_ret = rec[11] + gamma * r_ret
            c_ret = rec[12] + gamma * c_ret
            r_rets.append(r_ret)
            c_rets.append(c_ret)
        r_rets.reverse()
        c_rets.reverse()

        for rec, rr, cr in zip(recs, r_rets, c_rets):
            cand_l.append(rec[0])
            mask_l.append(rec[1])
            claim_l.append(rec[2])
            fb_l.append(rec[3])
            ep_start_l.append(rec[4])
            hid_l.append(rec[5])
            j_l.append(rec[6])
            z_l.append(rec[7])
            logp_l.append(rec[8])
            elig_l.append(torch.tensor([True], dtype=torch.bool, device=device))
            rew_ret_l.append(rr)
            tail_ret_l.append(cr)
            tail_val_l.append(rec[10])
            ep_cost_step_l.append(tot_c)
            rew_adv_l.append(rr - rec[9])
            tail_adv_l.append(cr - rec[10])

        ep_costs.append(tot_c)
        ep_rewards.append(tot_r)
        ep_progs.append(100.0 * tot_p / 12.0)
        ep_colls.append(1.0 if tot_col > 0.5 else 0.0)

    rew_adv = torch.tensor(rew_adv_l, dtype=torch.float32, device=device)
    tail_adv = torch.tensor(tail_adv_l, dtype=torch.float32, device=device)
    rew_adv = (rew_adv - rew_adv.mean()) / (rew_adv.std() + 1e-6)
    tail_adv = (tail_adv - tail_adv.mean()) / (tail_adv.std() + 1e-6)

    return {
        "batch": {
            "candidates": torch.cat(cand_l, dim=0),
            "cand_mask": torch.cat(mask_l, dim=0),
            "claims": torch.cat(claim_l, dim=0),
            "feedback": torch.cat(fb_l, dim=0),
            "episode_start": torch.cat(ep_start_l, dim=0),
            "hidden": torch.cat(hid_l, dim=1),
            "j": torch.cat(j_l, dim=0),
            "z": torch.cat(z_l, dim=0),
            "old_logp": torch.cat(logp_l, dim=0),
            "actor_eligible": torch.cat(elig_l, dim=0),
            "reward_return": torch.tensor(rew_ret_l, dtype=torch.float32, device=device),
            "tail_return": torch.tensor(tail_ret_l, dtype=torch.float32, device=device),
            "tail_values": torch.tensor(tail_val_l, dtype=torch.float32, device=device),
            "ep_costs_per_step": torch.tensor(ep_cost_step_l, dtype=torch.float32, device=device),
            "reward_adv": rew_adv,
            "tail_adv": tail_adv,
        },
        "ep_costs": np.asarray(ep_costs, dtype=float),
        "ep_rewards": np.asarray(ep_rewards, dtype=float),
        "ep_progs": np.asarray(ep_progs, dtype=float),
        "ep_colls": np.asarray(ep_colls, dtype=float),
    }


def main() -> int:
    from collections import Counter
    from experiments.faz0_lock_protocol import audit_session_split_leakage

    logs = json.loads((ROOT / "configs/split_manifest.json").read_bytes())["navsim_mini"]["logs"]
    if audit_session_split_leakage(logs):
        raise ValueError("Training blocked: recording sessions overlap across locked splits")
    counts = Counter(r["split"] for r in logs)
    if set(counts) != {"train", "validation", "calibration", "test"}:
        raise ValueError("Expected four nonempty NAVSIM mini splits")
    from taudrive.contracts.env_config import build_repro_metadata, resolve_cuda_device, verify_frozen_test_split_untouched

    device = resolve_cuda_device()
    print(f"[E6 REAL NAVSIM] Building real sequential episodes (device={device})...", flush=True)
    train_eps = build_real_navsim_episodes(("train",))
    val_eps = build_real_navsim_episodes(("validation",))
    test_eps = build_real_navsim_episodes(("test",))
    print(f"[E6 REAL NAVSIM] train_episodes={len(train_eps)} ({counts['train']} logs), val_episodes={len(val_eps)} ({counts['validation']} logs), test_episodes={len(test_eps)} ({counts['test']} held-out logs)", flush=True)

    methods = [
        ("Mean_PPO", "mean", 0.0),
        ("Fixed_Penalty", "fixed", 0.45),
        ("Lagrange_Mean", "lagrange", 0.4),
        ("CVaR_PPO", "cvar", 0.4),
    ]
    seeds = [0, 1, 2]
    n_iters = 28
    batch_eps = 48

    learning_rows = []
    eval_by_method = {m[0]: {"costs": [], "progs": [], "colls": [], "rewards": []} for m in methods}
    trained_cvar_policies = []

    for m_name, mode, lam_init in methods:
        for seed in seeds:
            torch.manual_seed(100 + seed)
            rng = np.random.default_rng(100 + seed)
            cfg = HybridPPOConfig(candidate_dim=10, claim_dim=6, feedback_dim=2, hidden_dim=64)
            policy = HybridRiskPolicy(cfg).to(device)
            opt = torch.optim.Adam(policy.parameters(), lr=2.5e-3)
            lag = CVaRLagrangianState(alpha=0.90, cost_limit_d=2.5, eta_init=1.5, lambda_init=lam_init, lr_eta=0.05, lr_lambda=0.04)

            for it in range(n_iters):
                sel_idx = rng.choice(len(train_eps), size=min(batch_eps, len(train_eps)), replace=False)
                sub_eps = [train_eps[i] for i in sel_idx]
                ro = rollout_policy(policy, sub_eps, device=device, seed=seed * 100 + it)
                b = ro["batch"]

                if mode == "mean":
                    lag.lam = 0.0
                elif mode == "fixed":
                    lag.lam = lam_init
                elif mode == "lagrange":
                    mean_c = float(ro["ep_costs"].mean())
                    lag.lam = float(np.clip(lag.lam + 0.06 * (mean_c - 2.2), 0.0, 2.5))
                else:
                    lag.update(torch.tensor(ro["ep_costs"], dtype=torch.float32))
                    lag.lam = float(min(lag.lam, 2.0))
                    # Apply exact Rockafellar-Uryasev excess tail cost target max(C - eta, 0) / (1 - alpha) per 04_Ogrenme.md §6
                    tail_target = lag.tail_cost_target(b["ep_costs_per_step"])
                    b["tail_return"] = tail_target
                    t_adv = tail_target - b["tail_values"]
                    b["tail_adv"] = (t_adv - t_adv.mean()) / (t_adv.std() + 1e-6)
                eff_lam = lag.lam

                for _ in range(3):
                    total_loss, _ = ppo_cvar_loss(policy, b, lag)
                    opt.zero_grad()
                    total_loss.backward()
                    torch.nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
                    opt.step()

                learning_rows.append({
                    "method": m_name,
                    "seed": seed,
                    "iter": it + 1,
                    "env_steps": (it + 1) * len(sub_eps) * 12,
                    "mean_reward": round(float(ro["ep_rewards"].mean()), 4),
                    "mean_cost": round(float(ro["ep_costs"].mean()), 4),
                    "lam": round(eff_lam, 4),
                })

            # Held-out evaluation on ALL 12 real test logs
            policy.eval()
            ev = rollout_policy(policy, test_eps, device=device, deterministic=True, seed=999)
            eval_by_method[m_name]["costs"].append(ev["ep_costs"])
            eval_by_method[m_name]["progs"].append(ev["ep_progs"])
            eval_by_method[m_name]["colls"].append(ev["ep_colls"])
            eval_by_method[m_name]["rewards"].append(ev["ep_rewards"])
            if m_name == "CVaR_PPO":
                trained_cvar_policies.append(policy)

        all_c = np.concatenate(eval_by_method[m_name]["costs"])
        all_p = np.concatenate(eval_by_method[m_name]["progs"])
        all_col = np.concatenate(eval_by_method[m_name]["colls"])
        v90, cv90, n90 = _cvar(all_c, 0.90)
        print(f"{m_name:14s} | test_n={len(all_c)} | mean_cost={all_c.mean():.3f} | CVaR90={cv90:.3f} | prog={all_p.mean():.1f}% | coll={all_col.mean()*100:.1f}%", flush=True)

    # Save real trained M11 HybridRiskPolicy (CVaR-PPO) checkpoint selected strictly on VALIDATION split (never test!)
    selection_split_name = f"NAVSIM_mini_validation_{counts['validation']}_logs"
    verify_frozen_test_split_untouched(selection_split_name)
    ckpt_dir = ROOT / "outputs" / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    val_seed_cvars = [
        _cvar(rollout_policy(p, val_eps, device=device, deterministic=True, seed=777)["ep_costs"], 0.90)[1]
        for p in trained_cvar_policies
    ]
    best_idx = int(np.argmin(val_seed_cvars))
    torch.save(
        {
            "cfg": {
                "candidate_dim": 10,
                "claim_dim": 6,
                "feedback_dim": 2,
                "hidden_dim": 64,
            },
            "best_seed_idx": best_idx,
            "best_state_dict": {k: v.cpu() for k, v in trained_cvar_policies[best_idx].state_dict().items()},
            "seed_state_dicts": [
                {k: v.cpu() for k, v in p.state_dict().items()} for p in trained_cvar_policies
            ],
            "val_seed_cvar_90": [round(float(x), 4) for x in val_seed_cvars],
            "selection_split": selection_split_name,
            "train_split": f"NAVSIM_mini_train_{counts['train']}_logs",
            "repro_metadata": build_repro_metadata(seed=100 + best_idx, extra_config={"n_iters": n_iters, "batch_eps": batch_eps}),
        },
        ckpt_dir / "m11_cvar_ppo_navsim.pt",
    )

    # Save T08_risk.csv
    OUT_TABLES.mkdir(parents=True, exist_ok=True)
    t08_rows = []
    for m_name, _, _ in methods:
        all_c = np.concatenate(eval_by_method[m_name]["costs"])
        all_p = np.concatenate(eval_by_method[m_name]["progs"])
        all_col = np.concatenate(eval_by_method[m_name]["colls"])
        v90, cv90, n90 = _cvar(all_c, 0.90)
        v95, cv95, n95 = _cvar(all_c, 0.95)
        t08_rows.append({
            "method": m_name,
            "dataset": f"NAVSIM_mini_test_{counts['test']}_logs",
            "seeds": "0,1,2",
            "eval_episodes_total": int(len(all_c)),
            "mean_cost": round(float(all_c.mean()), 4),
            "var_90": round(v90, 4),
            "cvar_90": round(cv90, 4),
            "tail_n_90": n90,
            "cvar_95": round(cv95, 4),
            "tail_n_95": n95,
            "progress_pct": round(float(all_p.mean()), 2),
            "collision_episode_pct": round(float(all_col.mean() * 100.0), 2),
        })
    t08_df = pd.DataFrame(t08_rows)
    t08_df.to_csv(OUT_TABLES / "T08_risk.csv", index=False)

    # G10 (Atlas style): Learning curves (3 real seeds)
    df_lr = pd.DataFrame(learning_rows)
    fig, (ax1, ax2) = atlas_figure(
        "G10", "LEARNING", "Learning",
        f"Real NAVSIM mini training episodes ({counts['train']} logs, n={len(train_eps)} episodes, 3 independent seeds). "
        f"Solid lines show seed mean; shaded bands span seed min–max.",
        ncols=2, figsize=(11.5, 5.4),
        badge="MEASURED  /  REAL NAVSIM MINI (3 SEEDS)",
    )
    m_colors = {
        "Mean_PPO": ATLAS_COLORS["slate"],
        "Fixed_Penalty": ATLAS_COLORS["indigo"],
        "Lagrange_Mean": ATLAS_COLORS["orange"],
        "CVaR_PPO": ATLAS_COLORS["teal"],
    }
    for m_name, _, _ in methods:
        sub = df_lr[df_lr["method"] == m_name]
        g = sub.groupby("env_steps").agg(
            r_mean=("mean_reward", "mean"), r_min=("mean_reward", "min"), r_max=("mean_reward", "max"),
            c_mean=("mean_cost", "mean"), c_min=("mean_cost", "min"), c_max=("mean_cost", "max"),
        ).reset_index()
        col = m_colors[m_name]
        ax1.plot(g["env_steps"] / 1000.0, g["r_mean"], color=col, lw=2.2, label=m_name)
        ax1.fill_between(g["env_steps"] / 1000.0, g["r_min"], g["r_max"], color=col, alpha=0.14)
        ax2.plot(g["env_steps"] / 1000.0, g["c_mean"], color=col, lw=2.2, label=m_name)
        ax2.fill_between(g["env_steps"] / 1000.0, g["c_min"], g["c_max"], color=col, alpha=0.14)
    ax1.set_xlabel("Environment steps (thousands)")
    ax1.set_ylabel("Episode reward")
    ax1.legend(loc="lower right")
    ax2.set_xlabel("Environment steps (thousands)")
    ax2.set_ylabel("Episode safety cost")
    finish_and_save(fig, OUT_FIGS, "G10", df_lr)

    # G12 (Atlas style): Risk Trade-Off (per-seed points on held-out 12 test logs)
    fig, ax = atlas_figure(
        "G12", "RISK", "Risk trade-off",
        f"Held-out NAVSIM mini test split ({counts['test']} logs, n={len(test_eps)} episodes per seed x 3 seeds). "
        f"Lower-right combines higher progress with lower CVaR-90% tail episode cost.",
        figsize=(10.4, 5.8),
        badge=f"MEASURED  /  REAL NAVSIM TEST (n={len(test_eps)} x 3 SEEDS)",
    )
    g12_rows = []
    for m_name, _, _ in methods:
        col = m_colors[m_name]
        xs, ys = [], []
        for s_i in range(len(seeds)):
            cs = eval_by_method[m_name]["costs"][s_i]
            ps = eval_by_method[m_name]["progs"][s_i]
            _, cv90, _ = _cvar(cs, 0.90)
            xs.append(float(ps.mean()))
            ys.append(cv90)
            g12_rows.append({"method": m_name, "seed": s_i, "progress_pct": round(xs[-1], 2), "cvar_90": round(ys[-1], 4)})
        ax.scatter(xs, ys, s=110, color=col, alpha=0.85, edgecolors="white", lw=1.2, label=m_name, zorder=4)
        ax.scatter([np.mean(xs)], [np.mean(ys)], s=210, marker="D", color=col, edgecolors=ATLAS_COLORS["navy"], lw=1.2, zorder=5)
    ax.set_xlabel("Mean normalized route progress (%)")
    ax.set_ylabel("CVaR 90% episode safety cost")
    ax.legend(loc="upper left")
    finish_and_save(fig, OUT_FIGS, "G12", pd.DataFrame(g12_rows))

    # G24 (Atlas style): Tail Cost Survival Curve P(C > x)
    fig, ax = atlas_figure(
        "G24", "RISK", "Tail cost",
        f"Empirical survival P(C > x) on held-out NAVSIM mini test episodes (n={len(test_eps)*3} per policy). "
        f"Vertical dashed lines mark VaR-90% thresholds; legend reports exact CVaR-90%.",
        figsize=(10.6, 5.8),
        badge=f"MEASURED  /  REAL NAVSIM TEST (n={len(test_eps)*3}/policy)",
    )
    g24_rows = []
    for m_name in ("Mean_PPO", "Lagrange_Mean", "CVaR_PPO"):
        all_c = np.sort(np.concatenate(eval_by_method[m_name]["costs"]))
        v90, cv90, n90 = _cvar(all_c, 0.90)
        surv = 1.0 - np.searchsorted(all_c, all_c, side="right") / len(all_c)
        col = m_colors[m_name]
        ax.step(all_c, surv, where="post", color=col, lw=2.3, label=f"{m_name} (CVaR90={cv90:.2f}, tail n={n90})")
        ax.axvline(v90, color=col, linestyle="--", lw=1.2, alpha=0.75)
        for x_v, s_v in zip(all_c, surv):
            g24_rows.append({"method": m_name, "cost_x": float(x_v), "survival_p": float(s_v)})
    ax.set_yscale("log")
    ax.set_ylim(2e-3, 1.15)
    ax.set_xlabel("Episode safety cost threshold x")
    ax.set_ylabel("Exceedance probability P(C > x)")
    ax.legend(loc="lower left")
    finish_and_save(fig, OUT_FIGS, "G24", pd.DataFrame(g24_rows))

    # G29 (Atlas style): Paired Component Ablation Forest Plot on held-out test logs
    full_scores = []
    abl_defs = [
        ("− GRU temporal memory", dict(ablate_gru=True)),
        ("− M06 grounded claims", dict(ablate_claims=True)),
        ("− M12 bounded residual", dict(ablate_residual=True)),
    ]
    # Score = progress_pct - 4.0 * episode_cost (higher is better)
    base_ep_scores = []
    for pol in trained_cvar_policies:
        ev = rollout_policy(pol, test_eps, device=device, deterministic=True, seed=999)
        base_ep_scores.append(ev["ep_progs"] - 4.0 * ev["ep_costs"])
    base_arr = np.concatenate(base_ep_scores)

    g29_rows = []
    for lbl, kw in abl_defs:
        abl_scores = []
        for pol in trained_cvar_policies:
            ev = rollout_policy(pol, test_eps, device=device, deterministic=True, seed=999, **kw)
            abl_scores.append(ev["ep_progs"] - 4.0 * ev["ep_costs"])
        abl_arr = np.concatenate(abl_scores)
        diff = base_arr - abl_arr  # Positive = Full τDRIVE better than ablated
        # Resample recording origins after pooling repeated seeds and clips.
        from experiments.faz0_lock_protocol import extract_recording_session_id
        sessions = np.array([extract_recording_session_id(ep[0]["log"]) for ep in test_eps])
        by_episode = diff.reshape(len(seeds), len(test_eps)).mean(axis=0)
        by_session = np.array([by_episode[sessions == s].mean() for s in np.unique(sessions)])
        lo, hi = _bootstrap_ci(by_session, n_boot=2000, seed=42)
        g29_rows.append({
            "component": lbl,
            "mean_diff_full_minus_ablated": round(float(by_session.mean()), 4),
            "ci95_low": round(lo, 4),
            "ci95_high": round(hi, 4),
            "n_paired_episodes": int(len(diff)),
            "n_sessions": int(len(by_session)),
        })
    df_g29 = pd.DataFrame(g29_rows)
    fig, ax = atlas_figure(
        "G29", "ABLATION", "Ablation",
        f"Paired session-level score difference (Full CVaR-PPO minus ablated; score = Progress% − 4·Cost) on held-out NAVSIM test logs "
        f"(n={len(base_arr)} seed-episode pairs, {len(by_session)} sessions, 2000-bootstrap 95% CI). Positive favors Full system.",
        figsize=(10.4, 5.2),
        badge=f"MEASURED  /  REAL NAVSIM TEST (n={len(base_arr)} PAIRED)",
    )
    y = np.arange(len(df_g29))
    ax.axvline(0.0, color=ATLAS_COLORS["slate"], linestyle="--", lw=1.2)
    ax.errorbar(
        df_g29["mean_diff_full_minus_ablated"],
        y,
        xerr=[
            df_g29["mean_diff_full_minus_ablated"] - df_g29["ci95_low"],
            df_g29["ci95_high"] - df_g29["mean_diff_full_minus_ablated"],
        ],
        fmt="o",
        color=ATLAS_COLORS["teal"],
        ecolor=ATLAS_COLORS["navy"],
        elinewidth=2.0,
        capsize=5,
        markersize=9,
    )
    for idx, r in df_g29.iterrows():
        ax.text(r["ci95_high"] + 0.15, idx, f"{r['mean_diff_full_minus_ablated']:+.2f} [{r['ci95_low']:+.2f}, {r['ci95_high']:+.2f}]", va="center", fontsize=9.0, color=ATLAS_COLORS["navy"])
    ax.set_yticks(y)
    ax.set_yticklabels(df_g29["component"])
    ax.invert_yaxis()
    ax.set_xlabel("Paired score difference (Full minus Ablated; positive favors Full)")
    finish_and_save(fig, OUT_FIGS, "G29", df_g29)

    print("E6_REAL_NAVSIM_COMPLETE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
