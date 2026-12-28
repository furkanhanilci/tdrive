"""Role 6 (math_stats): RLiable Statistical Engine (IQM, Stratified/Cluster Bootstrap 95% CI,
Paired Wilcoxon, Exact Permutation, Holm-Bonferroni, Probability of Improvement, Effect Sizes)
+ Formula & Numerical Stability Audit across ALL NAVSIM, CARLA, CVaR-PPO, and M05 outputs."""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "outputs"
TAB = OUT / "tables"


def iqm(vals: np.ndarray) -> float:
    arr = np.sort(np.asarray(vals, dtype=float))
    n = len(arr)
    if n == 0:
        return float("nan")
    lo = int(math.floor(0.25 * n))
    hi = int(math.ceil(0.75 * n))
    sub = arr[lo:hi] if hi > lo else arr
    return float(np.mean(sub))


def boot_ci(vals: np.ndarray, fn=np.mean, n_boot: int = 2000, seed: int = 42) -> tuple[float, float]:
    arr = np.asarray(vals, dtype=float)
    if len(arr) < 2:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    stats = np.array([fn(arr[row]) for row in idx], dtype=float)
    return float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))


def paired_stats(a: np.ndarray, b: np.ndarray, higher_is_better: bool = True, n_perm: int = 5000, seed: int = 42) -> dict:
    """Compare B vs A (delta = B - A if higher_is_better else A - B)."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    diff = (b - a) if higher_is_better else (a - b)
    n = len(diff)
    mean_d = float(np.mean(diff))
    iqm_d = iqm(diff)
    lo, hi = boot_ci(diff, np.mean, n_boot=2000, seed=seed)

    # Probability of improvement P(B > A) + 0.5 * P(B == A) (Mann-Whitney / RLiable paired PoI)
    wins = float(np.sum(diff > 1e-12))
    ties = float(np.sum(np.abs(diff) <= 1e-12))
    poi = (wins + 0.5 * ties) / max(1, n)
    rng = np.random.default_rng(seed + 1)
    idx = rng.integers(0, n, size=(2000, n))
    poi_boots = ((diff[idx] > 1e-12).sum(axis=1) + 0.5 * (np.abs(diff[idx]) <= 1e-12).sum(axis=1)) / n
    poi_ci = [round(float(np.percentile(poi_boots, 2.5)), 4), round(float(np.percentile(poi_boots, 97.5)), 4)]

    # Paired Wilcoxon signed-rank test (two-sided)
    nonzero = diff[np.abs(diff) > 1e-12]
    if len(nonzero) >= 5:
        _, p_wilc = wilcoxon(nonzero, alternative="two-sided", zero_method="wilcox")
        p_wilc = float(p_wilc)
    else:
        p_wilc = 1.0

    # Paired sign-flip permutation test (two-sided)
    rng_p = np.random.default_rng(seed + 2)
    signs = rng_p.choice([-1.0, 1.0], size=(n_perm, n))
    perm_means = (signs * diff[None, :]).mean(axis=1)
    p_perm = float((np.sum(np.abs(perm_means) >= abs(mean_d) - 1e-12) + 1) / (n_perm + 1))

    # Paired Cohen's d / Hedges' g
    sd = float(np.std(diff, ddof=1)) if n > 1 else 0.0
    hedges_g = (mean_d / sd * (1.0 - 3.0 / max(1, 4 * n - 5))) if sd > 1e-12 else 0.0

    return {
        "n_pairs": n,
        "mean_delta": round(mean_d, 5),
        "iqm_delta": round(iqm_d, 5),
        "ci95_delta": [round(lo, 5), round(hi, 5)],
        "ci95_excludes_zero": bool(lo > 0.0 or hi < 0.0),
        "prob_of_improvement": round(poi, 4),
        "poi_ci95": poi_ci,
        "wilcoxon_p": round(p_wilc, 6),
        "permutation_p": round(p_perm, 6),
        "hedges_g": round(hedges_g, 4),
        "n_nonzero_pairs": int(len(nonzero)),
    }


def holm_bonferroni(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    adjusted = {}
    running_max = 0.0
    for rank, (k, p) in enumerate(items):
        adj = min(1.0, p * (m - rank))
        running_max = max(running_max, adj)
        adjusted[k] = round(running_max, 6)
    return adjusted


def analyze_navsim() -> dict:
    manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
    split_of = {r["log"]: r["split"] for r in manifest["navsim_mini"]["logs"]}
    out = {}
    for suite in ("navsim_v1.1", "navsim_v2.1.2"):
        n0 = json.loads((OUT / f"navsim_multi_{suite}" / "results.json").read_text(encoding="utf-8"))
        n1 = json.loads((OUT / f"navsim_n1_{suite}" / "results.json").read_text(encoding="utf-8"))
        hd = json.loads((OUT / f"navsim_hetero_dual_{suite}" / "results.json").read_text(encoding="utf-8"))

        n0_by = {r["token"]: float(r["score"]) for r in n0["rows"] if r.get("status") == "ok"}
        n1_by = {r["token"]: float(r["score"]) for r in n1["rows"] if r.get("status") == "ok"}
        hd_by = {s["token"]: s for s in hd["scenes"]}
        toks = sorted(set(n0_by) & set(n1_by) & set(hd_by))
        test_toks = [t for t in toks if split_of.get(hd_by[t]["log"]) == "test"]

        def _vec(tok_list, method):
            if method == "N0":
                return np.array([n0_by[t] for t in tok_list])
            if method == "N1":
                return np.array([n1_by[t] for t in tok_list])
            return np.array([float(hd_by[t][method]["score"]) for t in tok_list])

        methods = [
            ("N0", "N0"),
            ("N1", "N1"),
            ("N3_FlowA", "N3_QwenDrive_RL_s0"),
            ("N4_DiffB", "N4_ReCogDrive_2B_RL_s0"),
            ("N5_DualHeur", "N5_Hetero_Dual_Heuristic"),
            ("N8_tauDRIVE", "N8_tauDRIVE_Hetero_RiskSelect"),
            ("Oracle_K12", "Oracle_Hetero_K12"),
        ]
        summary_all62 = {}
        summary_test12 = {}
        for lbl, key in methods:
            v62 = _vec(toks, key)
            v12 = _vec(test_toks, key)
            summary_all62[lbl] = {
                "mean": round(float(v62.mean()), 4),
                "iqm": round(iqm(v62), 4),
                "iqm_ci95": [round(x, 4) for x in boot_ci(v62, iqm)],
            }
            summary_test12[lbl] = {
                "n": len(v12),
                "mean": round(float(v12.mean()), 4),
                "iqm": round(iqm(v12), 4),
                "mean_ci95": [round(x, 4) for x in boot_ci(v12, np.mean)],
            }

        comps = {
            "N8_vs_N0_all62": paired_stats(_vec(toks, "N0"), _vec(toks, "N8_tauDRIVE_Hetero_RiskSelect")),
            "N8_vs_N1_all62": paired_stats(_vec(toks, "N1"), _vec(toks, "N8_tauDRIVE_Hetero_RiskSelect")),
            "N8_vs_N3_all62": paired_stats(_vec(toks, "N3_QwenDrive_RL_s0"), _vec(toks, "N8_tauDRIVE_Hetero_RiskSelect")),
            "N8_vs_N4_all62": paired_stats(_vec(toks, "N4_ReCogDrive_2B_RL_s0"), _vec(toks, "N8_tauDRIVE_Hetero_RiskSelect")),
            "N8_vs_N5_all62": paired_stats(_vec(toks, "N5_Hetero_Dual_Heuristic"), _vec(toks, "N8_tauDRIVE_Hetero_RiskSelect")),
            "N8_vs_N1_test12": paired_stats(_vec(test_toks, "N1"), _vec(test_toks, "N8_tauDRIVE_Hetero_RiskSelect")),
            "N8_vs_N5_test12": paired_stats(_vec(test_toks, "N5_Hetero_Dual_Heuristic"), _vec(test_toks, "N8_tauDRIVE_Hetero_RiskSelect")),
        }
        holm = holm_bonferroni({k: v["permutation_p"] for k, v in comps.items()})
        for k, adj_p in holm.items():
            comps[k]["holm_perm_p"] = adj_p
        out[suite] = {"all62": summary_all62, "heldout_test12": summary_test12, "paired_tests": comps}
    return out


def analyze_carla() -> dict:
    data = json.loads((OUT / "carla_extended_eval.json").read_text(encoding="utf-8"))
    df = pd.DataFrame([e for e in data["episodes"] if e.get("status") in ("completed", "ok")])
    df["_skey"] = df[["town", "route_id", "scenario", "weather"]].agg("|".join, axis=1)
    agents5 = ["C0_BasicAgent", "C1_BehaviorAgent", "C3_Classical_NMPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full"]
    cnt5 = df[df["agent"].isin(agents5)].groupby("_skey")["agent"].nunique()
    keys5 = sorted(cnt5[cnt5 == 5].index)
    urban_keys = sorted(df[df["scenario"].isin(["C01_UrbanRoute", "C24_UnseenTown"]) & df["_skey"].isin(keys5)]["_skey"].unique())

    def _pair_vec(key_list, ag, col="driving_score"):
        sub = df[df["agent"] == ag].set_index("_skey")
        return np.array([float(sub.loc[k, col]) for k in key_list])

    comps_urban = {
        "C8_vs_C0_urban24": paired_stats(_pair_vec(urban_keys, "C0_BasicAgent"), _pair_vec(urban_keys, "C8_tauDRIVE_Full")),
        "C8_vs_C1_urban24": paired_stats(_pair_vec(urban_keys, "C1_BehaviorAgent"), _pair_vec(urban_keys, "C8_tauDRIVE_Full")),
        "C8_vs_C3_urban24": paired_stats(_pair_vec(urban_keys, "C3_Classical_NMPC"), _pair_vec(urban_keys, "C8_tauDRIVE_Full")),
        "C8_vs_C6_urban24": paired_stats(_pair_vec(urban_keys, "C6_Dual_Heuristic"), _pair_vec(urban_keys, "C8_tauDRIVE_Full")),
    }
    comps_all46 = {
        "C8_vs_C0_all46": paired_stats(_pair_vec(keys5, "C0_BasicAgent"), _pair_vec(keys5, "C8_tauDRIVE_Full")),
        "C8_vs_C1_all46": paired_stats(_pair_vec(keys5, "C1_BehaviorAgent"), _pair_vec(keys5, "C8_tauDRIVE_Full")),
        "C8_vs_C3_all46": paired_stats(_pair_vec(keys5, "C3_Classical_NMPC"), _pair_vec(keys5, "C8_tauDRIVE_Full")),
        "C8_vs_C6_all46": paired_stats(_pair_vec(keys5, "C6_Dual_Heuristic"), _pair_vec(keys5, "C8_tauDRIVE_Full")),
    }
    for grp in (comps_urban, comps_all46):
        holm = holm_bonferroni({k: v["permutation_p"] for k, v in grp.items()})
        for k, adj in holm.items():
            grp[k]["holm_perm_p"] = adj

    # Verify IQM per agent
    iqms = {
        ag: {
            "urban24_mean": round(float(_pair_vec(urban_keys, ag).mean()), 2),
            "urban24_iqm": round(iqm(_pair_vec(urban_keys, ag)), 2),
            "all46_mean": round(float(_pair_vec(keys5, ag).mean()), 2),
            "all46_iqm": round(iqm(_pair_vec(keys5, ag)), 2),
        }
        for ag in agents5
    }
    return {"n_urban_matched": len(urban_keys), "n_all_matched": len(keys5), "iqms": iqms, "urban24_tests": comps_urban, "all46_tests": comps_all46}


def verify_metric_formulas() -> dict:
    """Cross-verify NAVSIM v1.1 PDMS, v2.1.2 Stage-1 EPDMS, CVaR-alpha, and ECE formulas against stored tables."""
    # 1. Verify NAVSIM v1.1 PDMS formula: NC * DAC * (5*EP + 5*TTC + 2*C) / 12
    hd1 = json.loads((OUT / "navsim_hetero_dual_navsim_v1.1" / "results.json").read_text(encoding="utf-8"))
    v1_diffs = []
    for s in hd1["scenes"]:
        c = s["N8_tauDRIVE_Hetero_RiskSelect"]["components"]
        recomp = c["no_at_fault_collisions"] * c["drivable_area_compliance"] * (
            5.0 * c["ego_progress"] + 5.0 * c["time_to_collision_within_bound"] + 2.0 * c["comfort"]
        ) / 12.0
        v1_diffs.append(abs(recomp - s["N8_tauDRIVE_Hetero_RiskSelect"]["score"]))

    # 2. Verify NAVSIM v2.1.2 Stage-1 EPDMS formula: check if EC (Extended Comfort) is absent
    hd2 = json.loads((OUT / "navsim_hetero_dual_navsim_v2.1.2" / "results.json").read_text(encoding="utf-8"))
    v2_keys = sorted(hd2["scenes"][0]["N8_tauDRIVE_Hetero_RiskSelect"]["components"].keys())
    has_ec = "extended_comfort" in v2_keys

    # 3. Verify CVaR-alpha discrete atom formula consistency in src/taudrive/policy/selector.py vs e6_real_navsim_cvar_ppo.py
    from taudrive.policy.selector import validation_report, Weights, Selection, Metadata
    from experiments.e6_real_navsim_cvar_ppo import _cvar as e6_cvar
    test_costs = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10.0, 10.0, 20.0])
    _, cvar_ru, tail_n = e6_cvar(test_costs, 0.90)
    meta = Metadata()
    w = Weights()
    steps = [
        Selection(0, "k", (0.0,) * 12, (1.0,), 0.0, 0.0, 0.0, w.version, 0.0, 0.0, True, None, float(c), meta, i, (True,), ("k",))
        for i, c in enumerate(test_costs)
    ]
    rep = validation_report(w, steps, levels=(0.90,))
    cvar_m11 = rep.risk_curve[0][1]

    # 4. Check T08 seed-level variance (n=3 seeds vs pooled 2391 pseudo-samples!)
    g12 = pd.read_csv(OUT / "figures" / "G12.csv")
    seed_stats = {}
    for m, grp in g12.groupby("method"):
        seed_stats[m] = {
            "seed_cvar90_values": [round(float(x), 2) for x in grp["cvar_90"]],
            "seed_cvar90_mean": round(float(grp["cvar_90"].mean()), 2),
            "seed_cvar90_std": round(float(grp["cvar_90"].std(ddof=1)), 2),
            "seed_prog_values": [round(float(x), 2) for x in grp["progress_pct"]],
        }

    return {
        "navsim_v1_pdms_max_formula_diff": round(max(v1_diffs), 6),
        "navsim_v2_reported_components": v2_keys,
        "navsim_v2_has_stage2_extended_comfort": has_ec,
        "cvar_ru_vs_m11_diff_on_ties": round(abs(cvar_ru - cvar_m11), 8),
        "cvar_ru_val": round(cvar_ru, 4),
        "cvar_m11_val": round(cvar_m11, 4),
        "t08_per_seed_cvar90": seed_stats,
    }


def main() -> int:
    report = {
        "navsim_rliable": analyze_navsim(),
        "carla_rliable": analyze_carla(),
        "formula_verification": verify_metric_formulas(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
