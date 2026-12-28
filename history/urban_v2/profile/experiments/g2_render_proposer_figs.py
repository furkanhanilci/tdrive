"""Render publication figures G07 and G08 from real GPU Qwen-Drive-1.0-4B G2 benchmark."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
IN_JSON = ROOT / "outputs" / "g2_qwen_drive_proposer_eval.json"
FIG_DIR = ROOT / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def save_fig(fig: plt.Figure, name: str) -> None:
    for ext in ("pdf", "svg", "png"):
        fig.savefig(FIG_DIR / f"{name}.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    data = json.loads(IN_JSON.read_text(encoding="utf-8"))
    df = pd.DataFrame(data["records"])
    df.to_csv(FIG_DIR / "G07_qwen_drive_proposer.csv", index=False)
    df.to_csv(FIG_DIR / "G08_proposer_diversity_latency.csv", index=False)

    trajs = data["trajectories_xy"]
    scenarios = ["straight_cruise", "left_turn", "right_turn", "red_light_approach"]
    titles = ["Straight Cruise (8 m/s)", "Left Turn (5.5 m/s)", "Right Turn (5.5 m/s)", "Red Light Approach (4.5 m/s)"]

    # G07: K=6 multimodal trajectory fans (planner-rl vs planner-sft, DIRECT vs REASONING)
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2))
    palette = {
        ("planner-rl", "DIRECT_PLANNING"): ("#1b9e77", "-", "RL Direct"),
        ("planner-rl", "REASONING_PLANNING"): ("#d95f02", "--", "RL Reasoning"),
        ("planner-sft", "DIRECT_PLANNING"): ("#7570b3", "-", "SFT Direct"),
        ("planner-sft", "REASONING_PLANNING"): ("#e7298a", ":", "SFT Reasoning"),
    }
    for ax, sc, title in zip(axes.flat, scenarios, titles):
        for (planner, mode), (col, ls, label) in palette.items():
            key = f"{planner}__{mode}__{sc}"
            arr = np.asarray(trajs[key], dtype=float)  # (K, T, 2)
            for k in range(arr.shape[0]):
                ax.plot(arr[k, :, 0], arr[k, :, 1], color=col, linestyle=ls, alpha=0.35, lw=1.1)
            mean_xy = arr.mean(axis=0)
            ax.plot(mean_xy[:, 0], mean_xy[:, 1], color=col, linestyle=ls, lw=2.2, label=label)
        ax.scatter([0.0], [0.0], color="black", s=45, zorder=5, label="Ego (t=0)")
        ax.set_title(title, fontsize=10.5)
        ax.set_xlabel("Forward X (m)")
        ax.set_ylabel("Lateral Y (m)")
        ax.grid(True, alpha=0.3)
        ax.axhline(0.0, color="gray", lw=0.6, alpha=0.4)
    axes[0, 0].legend(fontsize=8, loc="best")
    fig.suptitle(
        f"G07: Qwen-Drive-1.0-4B K=6 Multimodal Trajectory Proposals (GPU: {data['device']})",
        fontsize=12,
        fontweight="bold",
    )
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    save_fig(fig, "G07_qwen_drive_proposer")

    # G08: Latency vs Pairwise ADE Diversity across planner-rl / planner-sft & Direct / Reasoning
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))
    groups = df.groupby(["planner", "mode"], as_index=False).agg(
        lat_mean=("latency_s", "mean"),
        lat_std=("latency_s", "std"),
        ade_mean=("pairwise_ade_m", "mean"),
        ade_std=("pairwise_ade_m", "std"),
        ep_std=("endpoint_std_m", "mean"),
        det_diff=("determinism_k1_max_diff", "max"),
    )
    labels = [f"{r['planner']}\n{str(r['mode']).replace('_PLANNING', '')}" for _, r in groups.iterrows()]
    x = np.arange(len(groups))
    colors = ["#1b9e77", "#d95f02", "#7570b3", "#e7298a"]

    ax1.bar(x, groups["lat_mean"], yerr=groups["lat_std"], capsize=4, color=colors, edgecolor="black", lw=0.7)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=9)
    ax1.set_ylabel("Inference Latency for K=6 (s)")
    ax1.set_title("Wall-Clock Latency (RTX A5000, bfloat16)")
    ax1.grid(axis="y", alpha=0.3)
    for i, v in enumerate(groups["lat_mean"]):
        ax1.text(i, v + 0.08, f"{v:.2f}s", ha="center", va="bottom", fontsize=9)

    ax2.bar(x - 0.18, groups["ade_mean"], width=0.34, yerr=groups["ade_std"], capsize=3, color="#377eb8", edgecolor="black", lw=0.7, label="Pairwise ADE (m)")
    ax2.bar(x + 0.18, groups["ep_std"], width=0.34, color="#ff7f00", edgecolor="black", lw=0.7, label="Endpoint Std (m)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=9)
    ax2.set_ylabel("Trajectory Spread (m)")
    ax2.set_title("K=6 Sample Diversity (n=4 Canonical Scenes)")
    ax2.grid(axis="y", alpha=0.3)
    ax2.legend(fontsize=8.5)

    det_val = float(df["determinism_k1_max_diff"].max())
    fig.suptitle(
        f"G08: Proposer Latency & Diversity (K=1 Fixed-Seed Repeat Max Diff = {det_val:.2e} m)",
        fontsize=11.5,
        fontweight="bold",
    )
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save_fig(fig, "G08_proposer_diversity_latency")
    print("G07_G08_RENDERED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
