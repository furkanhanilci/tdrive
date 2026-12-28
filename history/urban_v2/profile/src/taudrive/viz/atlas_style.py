"""Unified publication-grade styling matching TAUDRIVE_Atlas.pdf.

Every figure carries:
  - Top-left header: ``τDRIVE  /  GXX  •  CATEGORY`` (#0E7478 bold)
  - Top-right provenance badge: ``MEASURED  /  REAL DATA (...)`` (#0F766E)
  - Main title in dark navy (#0F2537, 18pt bold)
  - Clean white canvas, top/right spines removed, subtle grid (alpha=0.22)
  - Bottom explanatory caption with n, CI method, benchmark version, and units
  - Exports .pdf, .svg, .png (300 dpi) alongside backing .csv
"""
from __future__ import annotations

from pathlib import Path
import textwrap
from typing import Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ATLAS_COLORS = {
    "teal": "#0E7478",
    "indigo": "#3B52A4",
    "orange": "#D96226",
    "navy": "#0F2537",
    "magenta": "#9E2A6B",
    "emerald": "#1F8A5B",
    "slate": "#5B6B7A",
    "amber": "#C98A1A",
    "crimson": "#B83232",
    "grid": "#D8E0E8",
    "spine": "#9AA8B6",
}

SERIES_CYCLE = [
    ATLAS_COLORS["teal"],
    ATLAS_COLORS["indigo"],
    ATLAS_COLORS["orange"],
    ATLAS_COLORS["magenta"],
    ATLAS_COLORS["navy"],
    ATLAS_COLORS["emerald"],
    ATLAS_COLORS["amber"],
    ATLAS_COLORS["crimson"],
]


def apply_atlas_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": ATLAS_COLORS["spine"],
        "axes.linewidth": 0.85,
        "axes.labelcolor": ATLAS_COLORS["navy"],
        "axes.labelsize": 10.5,
        "axes.titlesize": 11.5,
        "axes.titlecolor": ATLAS_COLORS["navy"],
        "axes.grid": True,
        "grid.color": ATLAS_COLORS["grid"],
        "grid.alpha": 0.55,
        "grid.linewidth": 0.65,
        "xtick.color": ATLAS_COLORS["navy"],
        "ytick.color": ATLAS_COLORS["navy"],
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "legend.frameon": False,
        "legend.fontsize": 9.2,
        "font.family": "DejaVu Sans",
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
    })


def style_axis(ax: plt.Axes, *, grid_axis: str = "both") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(ATLAS_COLORS["spine"])
    ax.spines["bottom"].set_color(ATLAS_COLORS["spine"])
    ax.grid(True, axis=grid_axis, color=ATLAS_COLORS["grid"], alpha=0.55, linewidth=0.65)
    ax.set_axisbelow(True)


def atlas_figure(
    g_code: str,
    category: str,
    title: str,
    caption: str,
    *,
    nrows: int = 1,
    ncols: int = 1,
    figsize: Tuple[float, float] = (11.2, 6.2),
    badge: str = "MEASURED  /  REAL DATA",
    badge_color: str = "#0F766E",
    gridspec_kw: dict | None = None,
    left: float = 0.09,
    right: float = 0.965,
    top: float = 0.77,
    bottom: float = 0.18,
) -> Tuple[plt.Figure, object]:
    apply_atlas_style()
    fig, axes = plt.subplots(
        nrows,
        ncols,
        figsize=figsize,
        gridspec_kw=gridspec_kw,
    )
    # Reserve crisp Atlas-style header & footer margins
    fig.subplots_adjust(left=left, right=right, top=top, bottom=bottom, wspace=0.28, hspace=0.38)

    # Top-left header
    fig.text(
        0.045,
        0.94,
        f"τDRIVE   /   {g_code}   •   {category.upper()}",
        fontsize=10.5,
        fontweight="bold",
        color=ATLAS_COLORS["teal"],
        ha="left",
        va="center",
    )
    # Top-right provenance badge
    fig.text(
        0.965,
        0.94,
        badge,
        fontsize=9.2,
        fontweight="bold",
        color=badge_color,
        ha="right",
        va="center",
    )
    # Main title
    fig.text(
        0.045,
        0.87,
        title,
        fontsize=18.0,
        fontweight="bold",
        color=ATLAS_COLORS["navy"],
        ha="left",
        va="center",
    )
    # Bottom wrapped caption (never clips right edge!)
    wrap_chars = max(85, int(figsize[0] * 10.8))
    wrapped = textwrap.fill(caption.strip(), width=wrap_chars)
    fig.text(
        0.045,
        0.075,
        wrapped,
        fontsize=8.8,
        color="#23374B",
        ha="left",
        va="top",
        linespacing=1.35,
    )

    if isinstance(axes, plt.Axes):
        style_axis(axes)
    else:
        for ax in axes.flat:
            style_axis(ax)
    return fig, axes


def finish_and_save(
    fig: plt.Figure,
    out_dir: Path,
    stem: str,
    df: pd.DataFrame | None = None,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    if df is not None:
        df.to_csv(out_dir / f"{stem}.csv", index=False)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(out_dir / f"{stem}.{ext}", dpi=300, facecolor="white")
    plt.close(fig)
