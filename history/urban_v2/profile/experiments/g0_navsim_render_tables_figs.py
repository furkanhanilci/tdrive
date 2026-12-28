"""Render T03 (NAVSIM v1.1 PDMS), T04 (NAVSIM v2.1.2 PDM stage 1), and G03, G04, G05, G06
strictly from real measured 62-log NAVSIM evaluation results.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUT_TABLES = ROOT / "outputs" / "tables"
OUT_FIGS = ROOT / "outputs" / "figures"


def boot_ci(vals: list[float], n_boot: int = 2000) -> tuple[float, float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    if len(arr) == 0:
        return (float("nan"), float("nan"), float("nan"))
    rng = np.random.default_rng(0)
    b = [float(rng.choice(arr, size=len(arr), replace=True).mean()) for _ in range(n_boot)]
    return float(arr.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def main() -> int:
    OUT_TABLES.mkdir(parents=True, exist_ok=True)
    OUT_FIGS.mkdir(parents=True, exist_ok=True)

    v1 = json.loads((ROOT / "outputs" / "navsim_multi_navsim_v1.1" / "results.json").read_text(encoding="utf-8"))
    v2 = json.loads((ROOT / "outputs" / "navsim_multi_navsim_v2.1.2" / "results.json").read_text(encoding="utf-8"))
    r1 = [r for r in v1["rows"] if r.get("status") == "ok"]
    r2 = [r for r in v2["rows"] if r.get("status") == "ok"]

    # T03: NAVSIM v1.1 PDMS by overall + split + analytical subsets N01..N04
    t03_rows = []
    subsets_v1 = [
        ("ALL_mini", r1),
        ("split_train", [r for r in r1 if r["split"] == "train"]),
        ("split_calibration", [r for r in r1 if r["split"] == "calibration"]),
        ("split_validation", [r for r in r1 if r["split"] == "validation"]),
        ("split_test", [r for r in r1 if r["split"] == "test"]),
        ("N01_straight", [r for r in r1 if "N01_straight" in r["tags"]]),
        ("N02_curve", [r for r in r1 if "N02_curve" in r["tags"]]),
        ("N03_stopped_ego", [r for r in r1 if "N03_stopped_ego" in r["tags"]]),
        ("N04_deceleration", [r for r in r1 if "N04_deceleration" in r["tags"]]),
    ]
    for label, grp in subsets_v1:
        mean_s, lo, hi = boot_ci([r["score"] for r in grp])
        t03_rows.append(
            {
                "method": "N0_ConstantVelocityAgent",
                "subset": label,
                "n_logs": len(grp),
                "pdms_mean": round(mean_s, 4) if grp else "",
                "ci95_low": round(lo, 4) if grp else "",
                "ci95_high": round(hi, 4) if grp else "",
                "ade_4s_m": round(float(np.mean([r["ade_4s_m"] for r in grp])), 4) if grp else "",
                "fde_4s_m": round(float(np.mean([r["fde_4s_m"] for r in grp])), 4) if grp else "",
                "status": "MEASURED" if grp else "EMPTY_SUBSET",
            }
        )
    # Explicitly document awaiting camera-based methods N2-N8 (no fabricated numbers!)
    for m_id in ("N2_TransFuser", "N3_QwenDrive_A", "N4_ReCogDrive_B", "N5_Dual_Heuristic", "N8_tauDRIVE_Full"):
        t03_rows.append(
            {
                "method": m_id,
                "subset": "ALL_mini",
                "n_logs": 0,
                "pdms_mean": "",
                "ci95_low": "",
                "ci95_high": "",
                "ade_4s_m": "",
                "fde_4s_m": "",
                "status": "AWAITING_NAVSIM_SENSOR_BLOBS",
            }
        )
    with (OUT_TABLES / "T03_navsim_v1_1.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(t03_rows[0].keys()))
        w.writeheader()
        w.writerows(t03_rows)

    # T04: NAVSIM v2.1.2 PDM stage-1 components
    comp_keys_v2 = [
        "no_at_fault_collisions", "drivable_area_compliance", "driving_direction_compliance",
        "traffic_light_compliance", "ego_progress", "time_to_collision_within_bound",
        "lane_keeping", "history_comfort",
    ]
    t04_rows = []
    for label, grp in (
        ("ALL_mini", r2),
        ("split_train", [r for r in r2 if r["split"] == "train"]),
        ("split_validation", [r for r in r2 if r["split"] == "validation"]),
        ("split_test", [r for r in r2 if r["split"] == "test"]),
        ("N01_straight", [r for r in r2 if "N01_straight" in r["tags"]]),
        ("N03_stopped_ego", [r for r in r2 if "N03_stopped_ego" in r["tags"]]),
    ):
        mean_s, lo, hi = boot_ci([r["score"] for r in grp])
        row = {
            "method": "N0_ConstantVelocityAgent",
            "subset": label,
            "n_logs": len(grp),
            "pdm_stage1_mean": round(mean_s, 4) if grp else "",
            "ci95_low": round(lo, 4) if grp else "",
            "ci95_high": round(hi, 4) if grp else "",
            "epdms_note": "Official stage-1 reactive IDM score (full EPDMS requires stage-2 two-frame mapping)",
        }
        for ck in comp_keys_v2:
            row[ck] = round(float(np.mean([r[ck] for r in grp])), 4) if grp else ""
        t04_rows.append(row)
    with (OUT_TABLES / "T04_navsim_v2_1_2.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(t04_rows[0].keys()))
        w.writeheader()
        w.writerows(t04_rows)

    # G03: NAVSIM v1.1 PDMS across splits & analytical subsets with 95% bootstrap CI
    plot_subs = [row for row in t03_rows if row["status"] == "MEASURED"]
    fig, ax = plt.subplots(figsize=(8.4, 4.3), layout="constrained")
    xs = np.arange(len(plot_subs))
    ys = [float(r["pdms_mean"]) for r in plot_subs]
    yerr_lo = [float(r["pdms_mean"]) - float(r["ci95_low"]) for r in plot_subs]
    yerr_hi = [float(r["ci95_high"]) - float(r["pdms_mean"]) for r in plot_subs]
    ax.errorbar(xs, ys, yerr=[yerr_lo, yerr_hi], fmt="o", color="#1565C0", capsize=4)
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{r['subset']}\n(n={r['n_logs']})" for r in plot_subs], rotation=22, ha="right", fontsize=8)
    ax.set_ylim(0.0, 1.05)
    ax.set_ylabel("PDMS (NAVSIM v1.1 official evaluator)")
    ax.set_title("G03 · NAVSIM v1.1 PDMS for N0 ConstantVelocityAgent (62 mini logs, 2000-bootstrap 95% CI)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.2)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G03.{ext}", dpi=300)
    plt.close(fig)

    # G04: NAVSIM v2.1.2 sub-score heatmap
    valid_t04 = [r for r in t04_rows if r["n_logs"] > 0]
    mat = np.array([[float(r[ck]) for ck in comp_keys_v2] for r in valid_t04], dtype=float)
    fig, ax = plt.subplots(figsize=(9.2, 4.2), layout="constrained")
    im = ax.imshow(mat, cmap="YlGnBu", vmin=0.0, vmax=1.0, aspect="auto")
    ax.set_xticks(range(len(comp_keys_v2)))
    ax.set_xticklabels([c.replace("_", "\n") for c in comp_keys_v2], fontsize=7)
    ax.set_yticks(range(len(valid_t04)))
    ax.set_yticklabels([f"{r['subset']} (n={r['n_logs']})" for r in valid_t04], fontsize=8)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            ax.text(j, i, f"{mat[i, j]:.2f}", ha="center", va="center", color="white" if mat[i, j] > 0.6 else "black", fontsize=8)
    fig.colorbar(im, ax=ax, label="Sub-score [0, 1]")
    ax.set_title("G04 · NAVSIM v2.1.2 Reactive Stage-1 Sub-Score Heatmap (N0, 62 mini logs)")
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G04.{ext}", dpi=300)
    plt.close(fig)

    # G05: Horizon FDE (1, 2, 3, 4 s) across overall vs straight vs curve
    fig, ax = plt.subplots(figsize=(7.0, 4.2), layout="constrained")
    hs = [1, 2, 3, 4]
    for label, grp, col in (
        ("ALL mini (n=62)", r1, "#1565C0"),
        ("N01 straight", [r for r in r1 if "N01_straight" in r["tags"]], "#2E7D32"),
        ("N02 curve", [r for r in r1 if "N02_curve" in r["tags"]], "#C62828"),
    ):
        if not grp:
            continue
        fdes = [float(np.mean([r[f"fde_{h}s_m"] for r in grp])) for h in hs]
        ax.plot(hs, fdes, "o-", color=col, label=f"{label} (n={len(grp)})")
    ax.set_xticks(hs)
    ax.set_xticklabels([f"{h} s" for h in hs])
    ax.set_xlabel("Forecast horizon (s)")
    ax.set_ylabel("Final Displacement Error FDE (m)")
    ax.set_title("G05 · Horizon Displacement Error on Real NAVSIM mini Logs (N0 Baseline)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.2)
    ax.legend(frameon=False, fontsize=8)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G05.{ext}", dpi=300)
    plt.close(fig)

    # G06: Stopping bias (initial speed vs 4s predicted & GT displacement)
    fig, ax = plt.subplots(figsize=(7.0, 4.2), layout="constrained")
    v0 = [r["init_speed_mps"] for r in r1]
    gt_d = [r["gt_disp_m"] for r in r1]
    pr_d = [r["pred_disp_m"] for r in r1]
    ax.scatter(v0, gt_d, alpha=0.75, color="#2E7D32", label="Human GT 4s progress (m)")
    ax.scatter(v0, pr_d, alpha=0.75, marker="^", color="#1565C0", label="N0 ConstantVelocity 4s progress (m)")
    ax.axvline(0.5, color="#C62828", ls="--", lw=1, label="N03 Stopped ego cutoff (0.5 m/s)")
    ax.set_xlabel("Initial ego speed (m/s)")
    ax.set_ylabel("4-second displacement / progress (m)")
    ax.set_title("G06 · Stopping Bias Analysis on Real NAVSIM mini Logs (n=62)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.2)
    ax.legend(frameon=False, fontsize=8)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G06.{ext}", dpi=300)
    plt.close(fig)
    print("NAVSIM_TABLES_FIGS_COMPLETE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
