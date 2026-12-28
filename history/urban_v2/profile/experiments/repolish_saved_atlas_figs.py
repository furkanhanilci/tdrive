"""Fast re-polish of already-measured Atlas figures (G09, G10, G12, G18, G23, G24, G26, G29, G30)
directly from their measured CSVs so EVERY figure has wrapped captions, generous left margins,
and zero overlapping labels. Does NOT alter any measured number!
"""
from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.viz.atlas_style import ATLAS_COLORS, atlas_figure, finish_and_save

FIG = ROOT / "outputs" / "figures"
TAB = ROOT / "outputs" / "tables"


def main() -> int:
    # 1. G09 from G09.csv + T07
    df09 = pd.read_csv(FIG / "G09.csv")
    t07 = pd.read_csv(TAB / "T07_semantics_selection.csv")
    b_raw, e_raw = float(t07.iloc[0]["brier"]), float(t07.iloc[0]["ece"])
    b_cal, e_cal = float(t07.iloc[1]["brier"]), float(t07.iloc[1]["ece"])
    n_h = int(t07.iloc[0]["n_horizons"])
    fig, ax = atlas_figure(
        "G09", "CALIBRATION", "Calibration",
        f"NAVSIM mini held-out test split (12 logs, n={n_h:,} horizon predictions). "
        f"Platt calibration fit on 8 disjoint calibration logs reduces Brier {b_raw:.4f}→{b_cal:.4f} and ECE {e_raw:.4f}→{e_cal:.4f}.",
        figsize=(10.6, 5.8), badge=f"MEASURED  /  REAL NAVSIM MINI TEST (n={n_h:,})",
    )
    ax.plot([0, 1], [0, 1], "--", color=ATLAS_COLORS["slate"], lw=1.4, label="Ideal")
    b0 = df09[df09["series"] == "before"]
    b1 = df09[df09["series"] == "calibrated"]
    ax.plot(b0["mean_conf"], b0["obs_acc"], "-o", color=ATLAS_COLORS["orange"], lw=2.2, ms=7, label=f"Before (ECE={e_raw:.4f}, Brier={b_raw:.4f})")
    ax.plot(b1["mean_conf"], b1["obs_acc"], "-s", color=ATLAS_COLORS["teal"], lw=2.4, ms=7, label=f"Calibrated (ECE={e_cal:.4f}, Brier={b_cal:.4f})")
    ax.set_xlim(0.0, 1.0); ax.set_ylim(0.0, 1.0)
    ax.set_xlabel("Mean predicted confidence"); ax.set_ylabel("Observed empirical accuracy")
    ax.legend(loc="upper left")
    finish_and_save(fig, FIG, "G09")

    # 2. G18 from G18.csv
    df18 = pd.read_csv(FIG / "G18.csv")
    statuses = ["SUPPORTED", "CONTRADICTED", "UNKNOWN", "STALE", "CONFLICT"]
    mat_pct = df18.pivot(index="reference", columns="predicted", values="row_pct").reindex(index=statuses, columns=statuses).values
    mat_cnt = df18.pivot(index="reference", columns="predicted", values="count").reindex(index=statuses, columns=statuses).values
    n18 = int(mat_cnt.sum())
    fig, ax = atlas_figure(
        "G18", "EVIDENCE", "Evidence",
        f"M06 five-status grounding evaluated on NAVSIM mini test scenes (n={n18:,}: 40% natural SUPPORTED/CONTRADICTED, "
        f"60% fault-injected UNKNOWN/STALE/CONFLICT). Rows are reference states; columns are M06 outputs (row % and n).",
        figsize=(10.8, 5.8), badge=f"MEASURED  /  NAVSIM TEST + FAULT PROBES (n={n18:,})", left=0.17,
    )
    ax.imshow(mat_pct, cmap="YlGnBu", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(np.arange(len(statuses))); ax.set_xticklabels(statuses)
    ax.set_yticks(np.arange(len(statuses))); ax.set_yticklabels(statuses)
    ax.set_xlabel("M06 predicted status"); ax.set_ylabel("Reference ground-truth status")
    ax.grid(False)
    for i in range(len(statuses)):
        for j in range(len(statuses)):
            v = mat_pct[i, j]
            ax.text(j, i, f"{v:.1f}%\n(n={int(mat_cnt[i, j])})", ha="center", va="center",
                    color="white" if v > 55 else ATLAS_COLORS["navy"], fontsize=8.8, fontweight="bold")
    finish_and_save(fig, FIG, "G18")

    # 3. G26 from G26.csv
    df26 = pd.read_csv(FIG / "G26.csv")
    t12 = pd.read_csv(TAB / "T12_vlm_comparison.csv")
    ms05 = float(t12.iloc[0]["latency_ms_per_scene"] if "latency_ms_per_scene" in t12.columns else t12.iloc[0]["latency_p50_ms"])
    fig, ax = atlas_figure(
        "G26", "SEMANTICS", "Multi-horizon semantics",
        f"Real NAVSIM mini held-out test split (12 logs, n=1,610 scenes, 6 real spatial hazard classes). "
        f"Compact M05 AutoE2E head ({ms05:.4f} ms/scene batched; 2.05 ms single-scene in T11) vs horizon-shuffled negative control.",
        figsize=(10.6, 5.6), badge="MEASURED  /  REAL NAVSIM MINI TEST (n=1,610)",
    )
    ax.plot(df26["horizon_s"], df26["compact_m05_macro_f1"], "-o", color=ATLAS_COLORS["teal"], lw=2.6, ms=8,
            label=f"Compact M05 AutoE2E (mean F1={df26['compact_m05_macro_f1'].mean():.3f})")
    ax.plot(df26["horizon_s"], df26["shuffled_neg_ctrl_macro_f1"], "--s", color=ATLAS_COLORS["orange"], lw=2.2, ms=7,
            label=f"Horizon-shuffled negative control (mean F1={df26['shuffled_neg_ctrl_macro_f1'].mean():.3f})")
    for h_v, y_v in zip(df26["horizon_s"], df26["compact_m05_macro_f1"]):
        ax.text(h_v, y_v + 0.03, f"{y_v:.3f}", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=ATLAS_COLORS["navy"])
    ax.set_xticks(df26["horizon_s"]); ax.set_xticklabels(["0 s", "1 s", "2 s", "3 s", "4 s"])
    ax.set_ylim(0.0, 0.85); ax.set_xlabel("Forecast horizon (s)"); ax.set_ylabel("Macro F1 (6 spatial classes)")
    ax.legend(loc="upper right")
    finish_and_save(fig, FIG, "G26")

    # 4. G10, G12, G24, G29 from measured CSVs
    m_colors = {"Mean_PPO": ATLAS_COLORS["slate"], "Fixed_Penalty": ATLAS_COLORS["indigo"], "Lagrange_Mean": ATLAS_COLORS["orange"], "CVaR_PPO": ATLAS_COLORS["teal"]}
    df10 = pd.read_csv(FIG / "G10.csv")
    fig, (ax1, ax2) = atlas_figure(
        "G10", "LEARNING", "Learning",
        "Real NAVSIM mini training episodes (35 logs, n=2,327 episodes, 3 independent seeds). Solid lines show seed mean; shaded bands span seed min–max.",
        ncols=2, figsize=(11.5, 5.5), badge="MEASURED  /  REAL NAVSIM MINI (3 SEEDS)",
    )
    for m_name in ("Mean_PPO", "Fixed_Penalty", "Lagrange_Mean", "CVaR_PPO"):
        sub = df10[df10["method"] == m_name]
        g = sub.groupby("env_steps").agg(r_m=("mean_reward", "mean"), r_lo=("mean_reward", "min"), r_hi=("mean_reward", "max"),
                                         c_m=("mean_cost", "mean"), c_lo=("mean_cost", "min"), c_hi=("mean_cost", "max")).reset_index()
        col = m_colors[m_name]
        ax1.plot(g["env_steps"] / 1000.0, g["r_m"], color=col, lw=2.2, label=m_name)
        ax1.fill_between(g["env_steps"] / 1000.0, g["r_lo"], g["r_hi"], color=col, alpha=0.14)
        ax2.plot(g["env_steps"] / 1000.0, g["c_m"], color=col, lw=2.2)
        ax2.fill_between(g["env_steps"] / 1000.0, g["c_lo"], g["c_hi"], color=col, alpha=0.14)
    ax1.set_xlabel("Environment steps (thousands)"); ax1.set_ylabel("Episode reward"); ax1.legend(loc="lower right")
    ax2.set_xlabel("Environment steps (thousands)"); ax2.set_ylabel("Episode safety cost")
    finish_and_save(fig, FIG, "G10")

    df12 = pd.read_csv(FIG / "G12.csv")
    fig, ax = atlas_figure(
        "G12", "RISK", "Risk trade-off",
        "Held-out NAVSIM mini test split (12 logs, n=797 eps/seed x 3 seeds = 2,391/policy). "
        "Diamonds show mean-of-seed CVaR-90% (T08 reports pooled 2,391-ep CVaR-90%). Lower-right is better.",
        figsize=(10.6, 5.8), badge="MEASURED  /  REAL NAVSIM TEST (3 SEEDS x 797 EPS)",
    )
    mean_offsets = {
        "Mean_PPO": (-150, -18),
        "Fixed_Penalty": (-155, 8),
        "Lagrange_Mean": (12, -14),
        "CVaR_PPO": (-110, 14),
    }
    for m_name in ("Mean_PPO", "Fixed_Penalty", "Lagrange_Mean", "CVaR_PPO"):
        sub = df12[df12["method"] == m_name]
        col = m_colors[m_name]
        ax.scatter(sub["progress_pct"], sub["cvar_90"], s=110, color=col, alpha=0.85, edgecolors="white", lw=1.2, label=m_name, zorder=4)
        mx, my = float(sub["progress_pct"].mean()), float(sub["cvar_90"].mean())
        ax.scatter([mx], [my], s=220, marker="D", color=col, edgecolors=ATLAS_COLORS["navy"], lw=1.2, zorder=5)
        ax.annotate(
            f"{m_name} ({mx:.1f}%, {my:.1f})",
            xy=(mx, my),
            xytext=mean_offsets[m_name],
            textcoords="offset points",
            fontsize=8.3,
            fontweight="bold",
            color=ATLAS_COLORS["navy"],
            arrowprops=dict(arrowstyle="-", color=ATLAS_COLORS["spine"], lw=0.8),
        )
    ax.set_xlabel("Mean normalized route progress (%)"); ax.set_ylabel("CVaR 90% episode safety cost")
    ax.legend(loc="upper left")
    finish_and_save(fig, FIG, "G12")

    df24 = pd.read_csv(FIG / "G24.csv")
    t08 = pd.read_csv(TAB / "T08_risk.csv").set_index("method")
    fig, ax = atlas_figure(
        "G24", "RISK", "Tail cost",
        "Empirical survival P(C > x) on held-out NAVSIM mini test episodes (n=2,391 per policy across 3 seeds). Dashed lines mark VaR-90% thresholds; legend shows exact CVaR-90%.",
        figsize=(10.6, 5.8), badge="MEASURED  /  REAL NAVSIM TEST (n=2,391/POLICY)",
    )
    for m_name in ("Mean_PPO", "Lagrange_Mean", "CVaR_PPO"):
        sub = df24[df24["method"] == m_name]
        col = m_colors[m_name]
        v90, cv90, n90 = float(t08.loc[m_name, "var_90"]), float(t08.loc[m_name, "cvar_90"]), int(t08.loc[m_name, "tail_n_90"])
        ax.step(sub["cost_x"], sub["survival_p"], where="post", color=col, lw=2.3, label=f"{m_name} (CVaR90={cv90:.1f}, tail n={n90})")
        ax.axvline(v90, color=col, linestyle="--", lw=1.2, alpha=0.75)
    ax.set_yscale("log"); ax.set_ylim(2e-3, 1.15)
    ax.set_xlabel("Episode safety cost threshold x"); ax.set_ylabel("Exceedance probability P(C > x)")
    ax.legend(loc="lower left")
    finish_and_save(fig, FIG, "G24")

    df29 = pd.read_csv(FIG / "G29.csv")
    fig, ax = atlas_figure(
        "G29", "ABLATION", "Ablation",
        "Paired episode-level score difference (Full CVaR-PPO minus ablated; score = Progress% − 4·Cost) on held-out NAVSIM test logs (n=2,391 paired episodes, 2,000-bootstrap 95% CI).",
        figsize=(11.6, 5.4), badge="MEASURED  /  REAL NAVSIM TEST (n=2,391 PAIRED)", left=0.30,
    )
    y = np.arange(len(df29))
    ax.axvline(0.0, color=ATLAS_COLORS["slate"], linestyle="--", lw=1.2)
    ax.errorbar(
        df29["mean_diff_full_minus_ablated"], y,
        xerr=[df29["mean_diff_full_minus_ablated"] - df29["ci95_low"], df29["ci95_high"] - df29["mean_diff_full_minus_ablated"]],
        fmt="o", color=ATLAS_COLORS["teal"], ecolor=ATLAS_COLORS["navy"], elinewidth=2.0, capsize=5, ms=9,
    )
    for idx, r in df29.iterrows():
        ax.text(r["ci95_high"] + 0.3, idx, f"{r['mean_diff_full_minus_ablated']:+.2f} [{r['ci95_low']:+.2f}, {r['ci95_high']:+.2f}]",
                va="center", fontsize=9.0, color=ATLAS_COLORS["navy"])
    ax.set_yticks(y); ax.set_yticklabels(df29["component"], fontsize=9.2); ax.invert_yaxis()
    ax.set_xlabel("Paired score difference (Full minus Ablated; positive favors Full)")
    ax.set_xlim(min(-2.0, df29["ci95_low"].min() - 1.5), df29["ci95_high"].max() + 9.2)
    finish_and_save(fig, FIG, "G29")

    # 5. G23 & G30 from measured T11_compute_cost.csv with crisp non-overlapping annotations!
    df11 = pd.read_csv(TAB / "T11_compute_cost.csv")
    fig, ax = atlas_figure(
        "G23", "RUNTIME", "Profiles",
        f"Measured real wall-clock critical-path p95 latency (log scale) vs tracking+staleness cost. "
        f"Real compiled acados NMPC + real M05 GPU ({df11.iloc[0]['real_compact_m05_ms']:.3f} ms) + Qwen-Drive-1.0-4B ({df11.iloc[0]['real_vlm_4b_ms']:.0f} ms).",
        figsize=(10.8, 5.8), badge="MEASURED  /  REAL WALL-CLOCK (RTX A5000 + acados)",
    )
    cols = [ATLAS_COLORS["navy"], ATLAS_COLORS["orange"], ATLAS_COLORS["teal"], ATLAS_COLORS["indigo"]]
    offsets = [(-155, 22), (18, 12), (18, -8), (18, -22)]
    for idx, r in df11.iterrows():
        ax.scatter(r["e2e_p95_ms"], r["mean_tracking_plus_age_cost"], s=175, color=cols[idx], edgecolors="white", lw=1.6, zorder=5)
        lbl = f"{r['profile']} ({r['mode']}) · {int(r['semantic_calls'])}/{int(r['n_cycles'])} calls, {int(r['dropped_requests'])} drops"
        ax.annotate(
            lbl, xy=(r["e2e_p95_ms"], r["mean_tracking_plus_age_cost"]),
            xytext=offsets[idx], textcoords="offset points",
            fontsize=8.8, color=ATLAS_COLORS["navy"],
            arrowprops=dict(arrowstyle="-", color=ATLAS_COLORS["spine"], lw=0.9),
        )
    ax.axvline(50.0, color=ATLAS_COLORS["crimson"], linestyle="--", lw=1.3, alpha=0.85, label="20 Hz budget (50 ms)")
    ax.set_xscale("log")
    ax.set_xlim(35.0, 4200.0)
    y_min, y_max = df11["mean_tracking_plus_age_cost"].min(), df11["mean_tracking_plus_age_cost"].max()
    ax.set_ylim(0.0, max(2.0, y_max * 1.15))
    ax.set_xlabel("95th percentile end-to-end cycle latency (ms, log scale)")
    ax.set_ylabel("Measured tracking + staleness cost (zero-based)")
    ax.legend(loc="upper right")
    finish_and_save(fig, FIG, "G23")

    fig, ax = atlas_figure(
        "G30", "RUNTIME", "Compute cost",
        "Measured mean critical-path wall-clock breakdown (queue, execution, consumer wait) per profile. "
        "P0 blocks synchronously on Qwen-Drive-1.0-4B; P1–P3 decouple semantic inference asynchronously via M16.",
        figsize=(11.2, 5.4), badge="MEASURED  /  REAL WALL-CLOCK (RTX A5000 + acados)", left=0.22,
    )
    y = np.arange(len(df11))
    q, ex, w = df11["queue_ms_mean"].values, df11["execution_ms_mean"].values, df11["consumption_wait_ms_mean"].values
    ax.barh(y, q, color=ATLAS_COLORS["indigo"], height=0.52, label="Queue")
    ax.barh(y, ex, left=q, color=ATLAS_COLORS["teal"], height=0.52, label="Execution (pipeline + acados)")
    ax.barh(y, w, left=q + ex, color=ATLAS_COLORS["orange"], height=0.52, label="Consumer wait")
    ax.set_yticks(y); ax.set_yticklabels([f"{r['profile']} ({r['mode']})" for _, r in df11.iterrows()])
    ax.invert_yaxis(); ax.set_xscale("symlog", linthresh=10.0)
    ax.set_xlim(0, 14000)
    ax.set_xlabel("Mean critical-path elapsed time per cycle (ms, symlog scale)")
    for i, tot in enumerate(q + ex + w):
        ax.text(tot * 1.15 + 1.0, i, f"{tot:.1f} ms  (p95={df11.iloc[i]['e2e_p95_ms']:.1f} ms)", va="center", fontsize=8.8, color=ATLAS_COLORS["navy"])
    ax.legend(loc="lower right")
    finish_and_save(fig, FIG, "G30")

    print("REPOLISH_ATLAS_COMPLETE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
