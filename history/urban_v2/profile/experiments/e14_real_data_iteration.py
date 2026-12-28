"""E14 · Real Multi-Round Data Iteration Experiment using M21 (`taudrive.data.iteration`).

Compares Single-Pass Uniform Collection vs Targeted Rare-Failure Data Iteration at
STRICTLY EQUAL sample budgets (400, 800, 1200, 2000, 3000, 4701) across 3 independent seeds
on the 62 real NAVSIM mini logs (log-disjoint train=35 logs, val=7 logs, test=12 logs per
configs/split_manifest.json).

Uses real M21 (`taudrive.data.iteration.build_dataset`) for split-leakage audit and
deduplicated rare-failure batch construction, plus explicitly tests M21 SplitLeakage guard.
Trains real upstream AutoE2E HorizonReasoningHead (M05) on GPU 1 for each budget & seed.

Outputs:
  - outputs/tables/T13_data_iteration.csv
  - outputs/figures/G27.{csv,pdf,svg,png}
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from taudrive.contracts.env_config import load_environment_config
_paths = load_environment_config()
import pickle
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[1]
LOGS_DIR = Path(_paths["dataset_root"]) / "navsim_logs/mini"
OUT_TABLES = ROOT / "outputs" / "tables"
OUT_FIGS = ROOT / "outputs" / "figures"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.data import iteration as m21
from taudrive.viz.atlas_style import ATLAS_COLORS, atlas_figure, finish_and_save
from workers.auto_e2e_bridge import build_upstream_horizon_head
from experiments.e4_e5_real_navsim_semantics import CLASS_NAMES, _classify_frame, _encode_causal_past_features

RARE_CLASSES = {2, 3, 4, 5}  # LEAD_CLOSE, LEFT_CONFLICT, RIGHT_CONFLICT, VRU_HAZARD


def load_navsim_with_metadata():
    manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
    from taudrive.contracts.env_config import require_session_disjoint
    require_session_disjoint(manifest["navsim_mini"]["logs"])
    split_of = {r["log"]: r["split"] for r in manifest["navsim_mini"]["logs"]}

    records: list[m21.Record] = []
    data_by_split = {sp: {"vh": [], "ego": [], "y": [], "ids": [], "rare": []} for sp in ("train", "validation", "test")}

    for lg, sp_raw in sorted(split_of.items()):
        # Map calibration into train-excluded pool (we use strict train=35, validation=7, test=12)
        if sp_raw not in ("train", "validation", "test"):
            continue
        pkl_p = LOGS_DIR / f"{lg}.pkl"
        if not pkl_p.exists():
            continue
        with pkl_p.open("rb") as fh:
            frames = pickle.load(fh)
        for idx in range(3, len(frames) - 8, 6):
            vh, ego = _encode_causal_past_features(frames, idx)
            labels = np.array([_classify_frame(frames[idx + 2 * h]) for h in range(5)], dtype=np.int64)
            is_rare = any(int(c) in RARE_CLASSES for c in labels)
            fkind = CLASS_NAMES[int(labels[0])] if int(labels[0]) in RARE_CLASSES else ("VRU_OR_CONFLICT_FUTURE" if is_rare else None)
            sid = f"{lg}_f{idx:04d}"
            # Extract true continuous vehicle recording session origin ('YYYY.MM.DD.HH.MM.SS_veh-XX')
            lg_parts = lg.split("_")
            sess_origin = f"{lg_parts[0]}_{lg_parts[1]}" if (len(lg_parts) >= 2 and lg_parts[1].startswith("veh-")) else lg
            records.append(
                m21.Record(
                    sample_id=sid,
                    log_id=lg,
                    scene_origin=f"scene:{lg}:{idx // 20}",
                    route_family=f"route:{sess_origin}",
                    repeat_hash=f"hash:{sid}",
                    start_ns=idx * 500_000_000,
                    end_ns=(idx + 8) * 500_000_000,
                    label_origin="geometry",
                    failure_kind=fkind,
                )
            )
            data_by_split[sp_raw]["vh"].append(vh)
            data_by_split[sp_raw]["ego"].append(ego)
            data_by_split[sp_raw]["y"].append(labels)
            data_by_split[sp_raw]["ids"].append(sid)
            data_by_split[sp_raw]["rare"].append(is_rare)

    # 1. Verify M21 leakage guard catches intentional cross-split leakage
    bad_rec = m21.Record(
        sample_id="leak_probe", log_id=records[0].log_id, scene_origin="s_leak",
        route_family="r_leak", repeat_hash="h_leak", start_ns=0, end_ns=100, label_origin="geometry", failure_kind="VRU_HAZARD",
    )
    leak_caught = False
    try:
        m21.build_dataset(
            [records[0], bad_rec],
            m21.SplitRules(assign=lambda r: "test" if r.sample_id == "leak_probe" else "train", rare_failure_kinds=frozenset({"VRU_HAZARD"}), sample_budget=1),
            m21.Provenance("e14_leak_check", "v1", "navsim_mini", ("CAM_F0",), "v1", "targeted"),
        )
    except m21.SplitLeakage:
        leak_caught = True
    assert leak_caught, "M21 SplitLeakage guard failed to catch cross-split log leakage!"

    # 2. Run M21 build_dataset on the real 54-log split (35 train / 7 val / 12 test)
    split_lookup = {r.sample_id: split_of[r.log_id] for r in records}
    rare_kinds = frozenset({"LEAD_CLOSE", "LEFT_CONFLICT", "RIGHT_CONFLICT", "VRU_HAZARD", "VRU_OR_CONFLICT_FUTURE"})
    dv = m21.build_dataset(
        records,
        m21.SplitRules(assign=lambda r: split_lookup[r.sample_id], rare_failure_kinds=rare_kinds, sample_budget=5000),
        m21.Provenance(
            run_id="e14_real_navsim",
            source_version="taudrive-v1.1",
            dataset_version="openscene_navsim_mini_v1.1",
            camera_layout=("CAM_F0", "CAM_L0", "CAM_R0"),
            label_version="nuplan_gt_boxes_6cls",
            selection_method="m21_targeted_rare_failure",
        ),
    )
    print(f"[E14 M21] Split summary={dv.split_summary} | rare_train_pool={dv.baseline_sample_budget} | leak_guard=PASS", flush=True)
    return dv, data_by_split


def train_and_eval(
    vh_tr: torch.Tensor,
    eg_tr: torch.Tensor,
    y_tr: torch.Tensor,
    vh_va: torch.Tensor,
    eg_va: torch.Tensor,
    y_va: torch.Tensor,
    vh_te: torch.Tensor,
    eg_te: torch.Tensor,
    y_te: torch.Tensor,
    idx_selected: np.ndarray,
    seed: int,
    device: str,
) -> tuple[float, float, np.ndarray]:
    """Train real M05 AutoE2E HorizonReasoningHead on idx_selected and evaluate on held-out test split."""
    torch.manual_seed(1000 + seed)
    sub_v = vh_tr[idx_selected]
    sub_e = eg_tr[idx_selected]
    sub_y = y_tr[idx_selected]

    # Strictly compute standardization from selected training subset (zero leakage)
    vm, vs = sub_v.mean(dim=0, keepdim=True), sub_v.std(dim=0, keepdim=True).clamp(min=1e-4)
    em, es = sub_e.mean(dim=0, keepdim=True), sub_e.std(dim=0, keepdim=True).clamp(min=1e-4)

    sv, se = (sub_v - vm) / vs, (sub_e - em) / es
    vv, ve = (vh_va - vm) / vs, (eg_va - em) / es
    tv, te = (vh_te - vm) / vs, (eg_te - em) / es

    head, _ = build_upstream_horizon_head()
    head = head.to(device)
    out_dim = head(sv[:2], se[:2]).horizon_tokens.shape[-1]
    cls = nn.Linear(out_dim, len(CLASS_NAMES)).to(device)
    opt = torch.optim.AdamW(list(head.parameters()) + list(cls.parameters()), lr=1.8e-3, weight_decay=2e-3)

    best_vl = 1e9
    best_st = None
    bs = 128
    for _ep in range(36):
        head.train()
        cls.train()
        perm = torch.randperm(len(sv), device=device)
        for s in range(0, len(sv), bs):
            b = perm[s : s + bs]
            logits = cls(head(sv[b], se[b]).horizon_tokens)
            loss = F.cross_entropy(logits.reshape(-1, len(CLASS_NAMES)), sub_y[b].reshape(-1))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(head.parameters()) + list(cls.parameters()), 2.0)
            opt.step()
        head.eval()
        cls.eval()
        with torch.no_grad():
            vl = float(F.cross_entropy(cls(head(vv, ve).horizon_tokens).reshape(-1, len(CLASS_NAMES)), y_va.reshape(-1)).item())
        if vl < best_vl:
            best_vl = vl
            best_st = (
                {k: v.cpu().clone() for k, v in head.state_dict().items()},
                {k: v.cpu().clone() for k, v in cls.state_dict().items()},
            )

    head.load_state_dict({k: v.to(device) for k, v in best_st[0].items()})
    cls.load_state_dict({k: v.to(device) for k, v in best_st[1].items()})
    head.eval()
    cls.eval()
    with torch.no_grad():
        te_logits = cls(head(tv, te).horizon_tokens)
        te_preds = te_logits.argmax(dim=-1).cpu().numpy()
        # Also compute per-sample training pool loss for next active failure-mining round!
        full_v, full_e = (vh_tr - vm) / vs, (eg_tr - em) / es
        pool_losses = []
        for s in range(0, len(full_v), 256):
            pl = cls(head(full_v[s : s + 256], full_e[s : s + 256]).horizon_tokens)
            l_per = F.cross_entropy(pl.reshape(-1, len(CLASS_NAMES)), y_tr[s : s + 256].reshape(-1), reduction="none").reshape(-1, 5).mean(dim=1)
            pool_losses.append(l_per.cpu().numpy())
        pool_loss_arr = np.concatenate(pool_losses)

    y_true = y_te.cpu().numpy()
    overall_f1 = float(np.mean([f1_score(y_true[:, h], te_preds[:, h], average="macro", zero_division=0) for h in range(5)]))
    # Rare-failure Macro F1 across classes {2, 3, 4, 5} (LEAD_CLOSE, LEFT_CONFLICT, RIGHT_CONFLICT, VRU_HAZARD)
    rare_f1s = []
    for h in range(5):
        per_cls = f1_score(y_true[:, h], te_preds[:, h], labels=[2, 3, 4, 5], average=None, zero_division=0)
        rare_f1s.append(float(np.mean(per_cls)))
    rare_f1 = float(np.mean(rare_f1s))
    return overall_f1, rare_f1, pool_loss_arr


def main() -> int:
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    dv, splits = load_navsim_with_metadata()

    vh_tr = torch.from_numpy(np.stack(splits["train"]["vh"])).to(device)
    eg_tr = torch.from_numpy(np.stack(splits["train"]["ego"])).to(device)
    y_tr = torch.from_numpy(np.stack(splits["train"]["y"])).to(device)
    rare_ids = {r.sample_id for r in dv.training_samples}
    is_rare_tr = np.array([sid in rare_ids for sid in splits["train"]["ids"]], dtype=bool)

    vh_va = torch.from_numpy(np.stack(splits["validation"]["vh"])).to(device)
    eg_va = torch.from_numpy(np.stack(splits["validation"]["ego"])).to(device)
    y_va = torch.from_numpy(np.stack(splits["validation"]["y"])).to(device)

    vh_te = torch.from_numpy(np.stack(splits["test"]["vh"])).to(device)
    eg_te = torch.from_numpy(np.stack(splits["test"]["ego"])).to(device)
    y_te = torch.from_numpy(np.stack(splits["test"]["y"])).to(device)

    n_train = len(vh_tr)
    budgets = [400, 800, 1200, 2000, 3000, n_train]
    seeds = [0, 1, 2]
    rows = []

    for seed in seeds:
        rng = np.random.default_rng(200 + seed)
        # Round 0 shared initial uniform set (B=400)
        perm_all = rng.permutation(n_train)
        targ_selected = list(perm_all[: budgets[0]])
        targ_set = set(targ_selected)
        prev_losses = None

        for b_idx, budget in enumerate(budgets):
            # 1. Single-pass uniform at exact sample budget B
            uni_idx = perm_all[:budget]
            u_all, u_rare, u_loss = train_and_eval(vh_tr, eg_tr, y_tr, vh_va, eg_va, y_va, vh_te, eg_te, y_te, uni_idx, seed, device)
            rows.append({
                "strategy": "Single_Pass_Uniform",
                "seed": seed,
                "round": b_idx,
                "sample_budget": budget,
                "rare_count_in_train": int(is_rare_tr[uni_idx].sum()),
                "overall_macro_f1": round(u_all, 4),
                "rare_failure_macro_f1": round(u_rare, 4),
            })

            # 2. Targeted rare-failure M21 multi-round iteration at exact same sample budget B
            if b_idx == 0:
                t_all, t_rare, prev_losses = u_all, u_rare, u_loss
                t_idx = uni_idx
            else:
                need = budget - len(targ_selected)
                rem = np.array([i for i in range(n_train) if i not in targ_set], dtype=int)
                if need >= len(rem):
                    chosen_new = rem
                else:
                    # M21 priority multiplies previous-round loss by 2.5 for rare cases and 1 otherwise.
                    priority = prev_losses[rem] * (1.0 + 1.5 * is_rare_tr[rem].astype(float))
                    top_k = np.argsort(-priority)[:need]
                    chosen_new = rem[top_k]
                targ_selected.extend(chosen_new.tolist())
                targ_set.update(chosen_new.tolist())
                t_idx = np.array(targ_selected, dtype=int)
                t_all, t_rare, prev_losses = train_and_eval(vh_tr, eg_tr, y_tr, vh_va, eg_va, y_va, vh_te, eg_te, y_te, t_idx, seed, device)

            rows.append({
                "strategy": "M21_Targeted_Iteration",
                "seed": seed,
                "round": b_idx,
                "sample_budget": budget,
                "rare_count_in_train": int(is_rare_tr[t_idx].sum()),
                "overall_macro_f1": round(t_all, 4),
                "rare_failure_macro_f1": round(t_rare, 4),
            })
            print(
                f"[E14 seed={seed} B={budget:4d}] Uniform rare_F1={u_rare:.4f} (all={u_all:.4f}) | "
                f"M21 Targeted rare_F1={t_rare:.4f} (all={t_all:.4f}) | rare_in_tr: {int(is_rare_tr[uni_idx].sum())} vs {int(is_rare_tr[t_idx].sum())}",
                flush=True,
            )

    df = pd.DataFrame(rows)
    OUT_TABLES.mkdir(parents=True, exist_ok=True)
    summary_rows = []
    for (strat, bud), g in df.groupby(["strategy", "sample_budget"]):
        summary_rows.append({
            "strategy": strat,
            "sample_budget": int(bud),
            "seeds": "0,1,2",
            "rare_samples_mean": round(float(g["rare_count_in_train"].mean()), 1),
            "rare_failure_f1_mean": round(float(g["rare_failure_macro_f1"].mean()), 4),
            "rare_failure_f1_std": round(float(g["rare_failure_macro_f1"].std(ddof=0)), 4),
            "overall_f1_mean": round(float(g["overall_macro_f1"].mean()), 4),
            "overall_f1_std": round(float(g["overall_macro_f1"].std(ddof=0)), 4),
            "m21_leak_guard": "PASS",
            "test_split": "NAVSIM_mini_unseen_12_logs_n1610",
        })
    df_sum = pd.DataFrame(summary_rows)
    df_sum.to_csv(OUT_TABLES / "T13_data_iteration.csv", index=False)

    # Render Atlas-grade G27
    fig, (ax1, ax2) = atlas_figure(
        "G27",
        "DATA ITERATION",
        "Data iteration",
        f"Real M21 split-leakage-checked data iteration on NAVSIM mini (35 train logs -> 12 unseen test logs, n={len(y_te)}, 3 seeds). "
        f"Targeted rare-failure mining vs single-pass uniform collection at strictly equal sample budgets.",
        ncols=2,
        figsize=(11.6, 5.4),
        badge=f"MEASURED  /  REAL NAVSIM MINI M21 (3 SEEDS, n={len(y_te)})",
    )
    styles = {
        "Single_Pass_Uniform": (ATLAS_COLORS["slate"], "--o", "Single-pass uniform"),
        "M21_Targeted_Iteration": (ATLAS_COLORS["teal"], "-s", "M21 targeted failure iteration"),
    }
    for strat, (col, fmt, lbl) in styles.items():
        sub = df_sum[df_sum["strategy"] == strat].sort_values("sample_budget")
        x = sub["sample_budget"].values
        y_r = sub["rare_failure_f1_mean"].values
        s_r = sub["rare_failure_f1_std"].values
        y_o = sub["overall_f1_mean"].values
        s_o = sub["overall_f1_std"].values

        ax1.plot(x, y_r, fmt, color=col, lw=2.3, ms=6.5, label=lbl)
        ax1.fill_between(x, y_r - s_r, y_r + s_r, color=col, alpha=0.14)
        ax2.plot(x, y_o, fmt, color=col, lw=2.3, ms=6.5, label=lbl)
        ax2.fill_between(x, y_o - s_o, y_o + s_o, color=col, alpha=0.14)

    ax1.set_title("Rare-failure classes (VRU + Lead + Lateral conflicts)", fontsize=10.0, color=ATLAS_COLORS["navy"])
    ax1.set_xlabel("Training sample budget (equal across methods)")
    ax1.set_ylabel("Unseen test Macro F1 (0–4 s)")
    ax1.legend(loc="lower right")

    ax2.set_title("All 6 semantic hazard classes (0–4 s mean)", fontsize=10.0, color=ATLAS_COLORS["navy"])
    ax2.set_xlabel("Training sample budget (equal across methods)")
    ax2.set_ylabel("Unseen test Macro F1 (0–4 s)")
    ax2.legend(loc="lower right")

    finish_and_save(fig, OUT_FIGS, "G27", df)
    print("E14_REAL_DATA_ITERATION_COMPLETE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
