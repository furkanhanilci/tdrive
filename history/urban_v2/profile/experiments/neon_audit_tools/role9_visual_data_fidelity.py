"""Role 9 (vis_vlm_critic): Data-to-Visual Consistency Verifier & Publication Asset Audit (G01-G45)."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
OUT = ROOT / "outputs"
FIG = OUT / "figures"
TAB = OUT / "tables"


def check_figure_assets() -> dict:
    present = []
    missing = []
    dpi_issues = []
    blank_or_tiny = []

    for i in range(1, 46):
        code = f"G{i:02d}"
        png = FIG / f"{code}.png"
        pdf = FIG / f"{code}.pdf"
        svg = FIG / f"{code}.svg"
        if not png.exists():
            missing.append(code)
            continue
        present.append(code)
        with Image.open(png) as im:
            w, h = im.size
            dpi = im.info.get("dpi", (0, 0))
            dpi_x = float(dpi[0]) if isinstance(dpi, (tuple, list)) and dpi else 0.0
            arr = np.asarray(im.convert("RGB"))
            std_val = float(arr.std())
        if dpi_x < 299.0:
            dpi_issues.append({"figure": code, "dpi": round(dpi_x, 1), "size": [w, h]})
        if w < 1200 or h < 600 or std_val < 5.0:
            blank_or_tiny.append({"figure": code, "size": [w, h], "pixel_std": round(std_val, 2)})

    return {
        "present_count": len(present),
        "missing_figures": missing,
        "dpi_lt_300": dpi_issues,
        "tiny_or_blank": blank_or_tiny,
    }


def check_data_visual_consistency() -> dict:
    mismatches = []

    # 1. G03.csv vs T03_navsim_v1_1.csv
    if (FIG / "G03.csv").exists() and (TAB / "T03_navsim_v1_1.csv").exists():
        g03 = pd.read_csv(FIG / "G03.csv")
        t03 = pd.read_csv(TAB / "T03_navsim_v1_1.csv")
        if len(g03) != len(t03) or not np.allclose(g03["pdms_mean"].values, t03["pdms_mean"].values, atol=1e-4):
            mismatches.append("G03.csv differs from T03_navsim_v1_1.csv")

    # 2. G04.csv vs T04_navsim_v2_1_2.csv
    if (FIG / "G04.csv").exists() and (TAB / "T04_navsim_v2_1_2.csv").exists():
        g04 = pd.read_csv(FIG / "G04.csv")
        t04 = pd.read_csv(TAB / "T04_navsim_v2_1_2.csv")
        if len(g04) != len(t04) or not np.allclose(g04["score"].values, t04["score"].values, atol=1e-4):
            mismatches.append("G04.csv differs from T04_navsim_v2_1_2.csv")

    # 3. G12.csv (per-seed CVaR) vs T08_risk.csv (pooled CVaR)
    if (FIG / "G12.csv").exists() and (TAB / "T08_risk.csv").exists():
        g12 = pd.read_csv(FIG / "G12.csv")
        t08 = pd.read_csv(TAB / "T08_risk.csv").set_index("method")
        for m, grp in g12.groupby("method"):
            seed_mean_cvar = float(grp["cvar_90"].mean())
            t08_cvar = float(t08.loc[m, "cvar_90"])
            if abs(seed_mean_cvar - t08_cvar) > 0.5:
                mismatches.append(f"G12 mean-of-seed CVaR90 ({seed_mean_cvar:.2f}) != T08 pooled CVaR90 ({t08_cvar:.2f}) for {m}")

    # 4. G31/G35/G36/G37/G40/G41 vs T06_carla.csv
    t06 = pd.read_csv(TAB / "T06_carla.csv").set_index("method")
    if (FIG / "G31.csv").exists():
        g31 = pd.read_csv(FIG / "G31.csv").set_index("agent")
        for ag in g31.index:
            if ag in t06.index:
                if abs(float(g31.loc[ag, "ds"]) - float(t06.loc[ag, "urban_driving_score_mean"])) > 0.15:
                    mismatches.append(f"G31 DS ({g31.loc[ag, 'ds']}) != T06 urban DS ({t06.loc[ag, 'urban_driving_score_mean']}) for {ag}")

    # 5. Check G13/G14 caption & CSV vs T10_nmpc.csv (steps=50 in render_atlas_core vs steps=45 in T10!)
    if (FIG / "G13.csv").exists() and (TAB / "T10_nmpc.csv").exists():
        g13 = pd.read_csv(FIG / "G13.csv")
        t10 = pd.read_csv(TAB / "T10_nmpc.csv")
        c02_t10 = t10[(t10["scenario"] == "C02_scurve") & (t10["controller"] == "Dynamic_NMPC_acados")].iloc[0]
        if len(g13) != int(c02_t10["steps"]):
            mismatches.append(f"G13.csv has {len(g13)} steps (C02 S-curve) while T10_nmpc.csv has {int(c02_t10['steps'])} steps (and G13 spec in G_Grafikler.md is C01/C03, not C02!)")

    # 6. Check G02.csv vs current split_manifest.json & AdditionalMaps
    if (FIG / "G02.csv").exists():
        g02 = pd.read_csv(FIG / "G02.csv")
        miss_row = g02[g02["split"] == "missing_maps"]
        if len(miss_row):
            mismatches.append(f"G02.csv still plots pre-AddMaps missing_count={int(miss_row.iloc[0]['missing_count'])} even though AdditionalMaps Town06/Town07 are installed and evaluated in G42")

    # 7. Check T12_vlm_comparison.csv vs G26.csv (latency & n_test_scenes mismatch)
    t12 = pd.read_csv(TAB / "T12_vlm_comparison.csv")
    t11 = pd.read_csv(TAB / "T11_compute_cost.csv")
    m05_t12_ms = float(t12.iloc[0]["latency_p50_ms"])
    m05_t11_ms = float(t11.iloc[0]["real_compact_m05_ms"])
    if abs(m05_t12_ms - m05_t11_ms) > 0.5:
        mismatches.append(f"M05 latency discrepancy across tables: T12 reports {m05_t12_ms} ms (batched 1610/batch!) vs T11 reports {m05_t11_ms} ms (single-scene batch=1) -> 386x mismatch!")

    # 8. Check G43 vs T06 matched_success_pct
    if (FIG / "G43.csv").exists():
        g43 = pd.read_csv(FIG / "G43.csv").set_index("agent")
        for ag in g43.index:
            if ag in t06.index and pd.notna(t06.loc[ag, "matched_success_pct"]):
                fail_rate_g43 = 100.0 * float(g43.loc[ag, "n_failed"]) / float(g43.loc[ag, "n_total"])
                succ_rate_t06 = float(t06.loc[ag, "matched_success_pct"])
                if abs((100.0 - fail_rate_g43) - succ_rate_t06) > 0.2:
                    mismatches.append(f"G43 fail rate ({fail_rate_g43:.2f}%) inconsistent with T06 matched_success_pct ({succ_rate_t06:.2f}%) for {ag}")

    # 9. Check G01 badge says '170/170 TESTS PASS' while pytest actually has 174+ tests
    core_txt = (ROOT / "experiments" / "render_atlas_core.py").read_text(encoding="utf-8")
    if "170/170" in core_txt:
        mismatches.append("G01 badge & caption hardcode stale '170/170 tests' (actual pytest suite is 174+ tests)")

    # 10. Check colorblind palette check (atlas_style.py uses teal #0E7478 + orange #D96226 + indigo #3B52A4, but also crimson #B83232 + emerald #1F8A5B together in G03!)
    return {
        "consistency_mismatches_count": len(mismatches),
        "mismatches": mismatches,
    }


def main() -> int:
    report = {
        "figure_assets": check_figure_assets(),
        "data_visual_consistency": check_data_visual_consistency(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
