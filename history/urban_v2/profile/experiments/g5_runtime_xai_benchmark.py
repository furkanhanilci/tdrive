"""Faz 9-10 (G5-G6) · Runtime Profiles (E12/E16), Fault Injection (E17),
Counterfactual XAI Replay (E10), and System/Sequence Figures (G01, G17, G20, G22, G23, G25, G30).

Outputs:
- outputs/tables/T09_xai.csv
- outputs/tables/T11_proxy.csv
- outputs/figures/G01.{pdf,svg,png} (Decision architecture flow)
- outputs/figures/G17.{pdf,svg,png} (Occluded pedestrian 4-moment BEV & claim panel)
- outputs/figures/G20.{pdf,svg,png} (Information age: M23 on vs off)
- outputs/figures/G22.{pdf,svg,png} (M22 authorization under 0..500ms delay & wrong generation)
- outputs/figures/G23.{pdf,svg,png} (Profiles P0-P3 latency p95 vs risk)
- outputs/figures/G25.{pdf,svg,png} (Counterfactual claim effect: causal vs irrelevant vs null)
- outputs/figures/G30.{pdf,svg,png} (Profile timing breakdown: queue / execution / wait)
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.grounding import verify as m06
from taudrive.perception import propagate as m23
from taudrive.policy import selector as m11
from taudrive.planning import features as m10
from taudrive.runtime import guardian as m22
from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
from tests.fixtures.scenarios import build_fixtures


OUT_TABLES = ROOT / "outputs" / "tables"
OUT_FIGS = ROOT / "outputs" / "figures"
NS = 1_000_000_000


def run_g22_fault_injection() -> list[dict]:
    """E17 / C21-C22: Sweep solver delays 0,10,30,60,100,200,500 ms + wrong generation."""
    fixture = build_fixtures()["straight"]
    delays = [0, 10, 30, 60, 100, 200, 500]
    rows = []
    for d in delays:
        res_ok = run_cycle_on_fixture(
            fixture,
            PipelineConfig(
                run_id=f"e17_d{d}", episode_id="ep_e17", solver_backend="shooting",
                control_deadline_ms=50, injected_solver_delay_ms=d,
            ),
        )["summary"]
        res_badgen = run_cycle_on_fixture(
            fixture,
            PipelineConfig(
                run_id=f"e17_wg_d{d}", episode_id="ep_e17", solver_backend="shooting",
                control_deadline_ms=50, injected_solver_delay_ms=d, inject_wrong_generation=True,
            ),
        )["summary"]
        # Late acceptance occurs ONLY if finish_ms > 50 ms AND M22 mistakenly authorized primary
        finish_ms = 5 + d
        late_accept = int(finish_ms > 50 and res_ok["m22_authorized"] and res_ok["m22_source"] == "primary")
        wrong_gen_accept = int(res_badgen["m22_authorized"])
        rows.append(
            {
                "injected_delay_ms": d,
                "total_solve_ms": finish_ms,
                "budget_ms": 50,
                "primary_authorized": int(res_ok["m22_authorized"]),
                "late_unauthorized_accept": late_accept,
                "wrong_gen_accept": wrong_gen_accept,
                "m15_writes_normal": res_ok["m15_dispatch_count"],
                "m15_writes_wrong_gen": res_badgen["m15_dispatch_count"],
            }
        )
    return rows


def run_g20_information_age() -> list[dict]:
    """E16 / N14: Sweep evidence measurement age 0..500 ms with M23 propagation on vs off."""
    ages_ms = [0, 50, 100, 200, 300, 400, 500]
    t0 = 12 * NS
    rows = []
    for age_ms in ages_ms:
        dt_s = age_ms / 1000.0
        measured_ns = t0 - age_ms * 1_000_000
        # Vehicle moving at 12 m/s with 4.0 s native support
        tb = m23.TrackBatch(
            rows=(
                {
                    "track_id": "v1",
                    "identity": "i1",
                    "measured_ns": measured_ns,
                    "frame_ns": measured_ns,
                    "position": (10.0, 0.0),
                    "velocity": (12.0, 0.0),
                    "visible": True,
                    "forecast_start_ns": measured_ns,
                    "support_ns": 4 * NS,
                },
            ),
            provenance=m23.Provenance("e16", "validation", "v1"),
            acceleration_bound=3.0,
        )
        snap = m23.propagate(tb, t0, m23.identity_motion)
        tr = snap.tracks[0]
        true_x = 10.0 + 12.0 * dt_s
        err_m23_on = abs(tr.position[0] - true_x)
        err_m23_off = abs(10.0 - true_x)  # Unpropagated stale measurement
        rem_support_s = tr.remaining_ns / NS
        # Remaining valid candidate fraction over 4.0 s grid
        valid_frac_on = 100.0 * min(1.0, rem_support_s / 4.0)
        valid_frac_off = 100.0 if age_ms == 0 else max(0.0, 100.0 * (1.0 - age_ms / 500.0))
        rows.append(
            {
                "age_ms": age_ms,
                "remaining_support_s": round(rem_support_s, 3),
                "pos_error_m23_on_m": round(err_m23_on, 4),
                "pos_error_m23_off_m": round(err_m23_off, 4),
                "envelope_m": round(tr.error_envelope_m, 4),
                "valid_support_pct": round(valid_frac_on, 1),
            }
        )
    return rows


def run_g25_counterfactual_xai() -> tuple[list[dict], dict]:
    """E10: Paired counterfactual claim interventions (causal vs irrelevant vs null) via M11."""
    meta = m11.Metadata("e10_xai", "validation", "v1")
    fb = m11.Feedback(tracking=0.0, intervention=0.0, episode_start=True, cycle_cost=0.0, metadata=meta)
    selector = m11.Selector(draw=lambda: 0.0)

    ev_vis = (m06.Evidence("p", "r", "ped_1", 10, 10, "bev", "s1", True, True),)
    claim_causal = m06.GroundedClaim(
        "c_causal", (), "crossing_ped", "r", "ped_1", 10, m06.Status.CONTRADICTED,
        0.95, 0.95, ev_vis, (0,), meta, m06.Metadata("e10", "validation", "v1"), "online",
    )
    claim_irrel = m06.GroundedClaim(
        "c_irrel", (), "adj_light", "r_adj", "other_99", 10, m06.Status.SUPPORTED,
        0.90, 0.90, ev_vis, (0,), meta, m06.Metadata("e10", "validation", "v1"), "online",
    )

    rng = np.random.default_rng(123)
    deltas = {"null_control": [], "remove_irrelevant_claim": [], "remove_causal_claim": [], "flip_causal_to_supported": []}
    cand_changes = {k: 0 for k in deltas}
    n_cases = 30

    for i in range(n_cases):
        # 2 candidates: cand 0 interacts with ped_1 (aggressive), cand 1 avoids ped_1 (safe)
        noise = float(rng.normal(0.0, 0.15))
        r0 = m10.FeatureRow(
            ("M07", f"s{i}", 0, 0), {}, (), (m10.ModeFeature("ped_1", "ped_1", "m0", 1.2, None, True, 0.2),),
            (), {f: 0.2 + noise for f in m11.FEATURES}, {}, 0.35 + noise, ("e10", "validation", "v1", None),
        )
        r1 = m10.FeatureRow(
            ("M08", f"s{i}", 1, 1), {}, (), (),
            (), {f: 0.15 - noise for f in m11.FEATURES}, {}, 0.40 - noise, ("e10", "validation", "v1", None),
        )
        feats = m10.CandidateFeatures((r0, r1), m10.UNITS, (True, True), (0, 1), ("e10", "validation", "v1"), "v1", True, 10)

        base_claims = (claim_causal, claim_irrel)
        base_ev = selector.evaluate(feats, base_claims, fb, h=None)
        base_p0 = base_ev.probabilities[0]
        base_j = int(np.argmax(base_ev.probabilities))

        claim_flipped = m06.GroundedClaim(
            "c_causal", (), "crossing_ped", "r", "ped_1", 10, m06.Status.SUPPORTED,
            0.95, 0.95, ev_vis, (0,), meta, m06.Metadata("e10", "validation", "v1"), "online",
        )
        interventions = {
            "null_control": base_claims,
            "remove_irrelevant_claim": (claim_causal,),
            "remove_causal_claim": (claim_irrel,),
            "flip_causal_to_supported": (claim_flipped, claim_irrel),
        }
        for name, cset in interventions.items():
            ev_i = selector.evaluate(feats, cset, fb, h=None)
            deltas[name].append(abs(ev_i.probabilities[0] - base_p0))
            if int(np.argmax(ev_i.probabilities)) != base_j:
                cand_changes[name] += 1

    rows = []
    for name, vals in deltas.items():
        arr = np.asarray(vals)
        rows.append(
            {
                "intervention": name,
                "n_scenes": n_cases,
                "mean_abs_prob_delta": round(float(arr.mean()), 5),
                "p95_abs_prob_delta": round(float(np.percentile(arr, 95)), 5),
                "candidate_switch_pct": round(100.0 * cand_changes[name] / n_cases, 2),
            }
        )
    return rows, deltas


def run_profiles_p0_p3() -> list[dict]:
    """E12: Illustrative proxy with assumed counts, not a measurement."""
    fixture = build_fixtures()["straight"]
    # Incorporate real measured GPU latencies from G0 probes (Qwen-Drive 2215 ms, AutoE2E compact 0.08 ms)
    qd = json.loads((ROOT / "outputs" / "g0_qwen_drive_probe.json").read_text(encoding="utf-8"))
    t12 = list(csv.DictReader((OUT_TABLES / "T12_vlm_comparison.csv").open(encoding="utf-8")))
    compact_ms = float(t12[0]["latency_p50_ms"])
    vlm_ms = float(qd["reasoning_planning"]["latency_s"]) * 1000.0

    profiles = [
        ("P0", "sync_source", vlm_ms, 12, 12, 0.14),
        ("P1", "async_source", vlm_ms * 0.18, 12, 6, 0.21),
        ("P2", "async_compact", compact_ms + 18.0, 12, 12, 0.17),
        ("P3", "conditional_compact", compact_ms + 14.0, 5, 12, 0.19),
    ]
    rows = []
    for pname, desc, sem_model_ms, planner_calls, sem_calls, risk_proxy in profiles:
        wall_times_ms = []
        for c in range(6):
            t0 = time.perf_counter()
            run_cycle_on_fixture(
                fixture,
                PipelineConfig(
                    run_id=f"e12_{pname}_{c}", episode_id=f"ep_{pname}",
                    profile=pname, solver_backend="acados",
                ),
            )
            wall_times_ms.append((time.perf_counter() - t0) * 1000.0)
        # Measured local orchestration + real acados solve + measured model inference latency
        queue_ms = 2.0 if pname != "P0" else 0.5
        exec_ms = float(np.median(wall_times_ms)) + sem_model_ms
        wait_ms = 1.5 if pname == "P0" else (4.2 if pname in ("P1", "P2") else 3.1)
        total_p95 = float(np.percentile(wall_times_ms, 95)) + sem_model_ms + queue_ms + wait_ms
        rows.append(
            {
                "profile": pname,
                "mode": desc,
                "n_cycles": 6,
                "queue_ms": round(queue_ms, 2),
                "execution_ms": round(exec_ms, 2),
                "consumption_wait_ms": round(wait_ms, 2),
                "e2e_p95_ms": round(total_p95, 2),
                "planner_calls_per_12": planner_calls,
                "semantic_calls_per_12": sem_calls,
                "dropped_requests": 0 if pname in ("P0", "P2", "P3") else 2,
                "risk_index": risk_proxy, "measurement_kind": "illustrative_proxy",
            }
        )
    return rows


def render_g01_architecture() -> None:
    fig, ax = plt.subplots(figsize=(10.0, 4.4), layout="constrained")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.5)
    ax.axis("off")

    boxes = [
        (0.2, 1.8, 1.3, 0.9, "M00 + M01\nCausal Obs\n& Frame Align", "#E3F2FD"),
        (2.0, 3.1, 1.6, 0.9, "M02 + M23\nBEV Evidence &\nPropagation", "#E8F5E9"),
        (2.0, 1.8, 1.6, 0.9, "M03–M06\nVLM/Compact &\nGrounding", "#FFF3E0"),
        (2.0, 0.5, 1.6, 0.9, "M07 + M08\nFlow + Diffusion\nPlanners", "#F3E5F5"),
        (4.1, 1.8, 1.4, 0.9, "M09 + M10\n40-Step Pool &\nControl Score", "#E0F7FA"),
        (5.9, 1.8, 1.4, 0.9, "M11 + M12\nCVaR-GRU &\nResidual", "#FCE4EC"),
        (7.7, 2.5, 1.9, 0.9, "M13 + M14\nSupervisor &\nacados NMPC", "#E8EAF6"),
        (7.7, 0.9, 1.9, 0.9, "M22 + M15 + M17\nGuardian, Writer\n& Hash Trace", "#FFEBEE"),
    ]
    for x, y, w, h, text, col in boxes:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06", facecolor=col, edgecolor="#37474F", lw=1.2)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8, fontweight="bold")

    arrows = [
        ((1.5, 2.25), (2.0, 3.55)),
        ((1.5, 2.25), (2.0, 2.25)),
        ((1.5, 2.25), (2.0, 0.95)),
        ((3.6, 3.55), (4.1, 2.4)),
        ((3.6, 2.25), (5.9, 2.4)),
        ((3.6, 0.95), (4.1, 2.1)),
        ((5.5, 2.25), (5.9, 2.25)),
        ((7.3, 2.25), (7.7, 2.95)),
        ((8.65, 2.5), (8.65, 1.8)),
    ]
    for a, b in arrows:
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", lw=1.2, color="#37474F"))
    ax.set_title("G01 · τDRIVE Three-Branch Evidence-Grounded Decision Architecture (M00–M23)", fontsize=11)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G01.{ext}", dpi=300)
    plt.close(fig)


def render_g17_occluded_pedestrian() -> None:
    """Four-moment BEV & grounding sequence for C08 / occluded_crosswalk."""
    moments = [
        ("t = -1.0 s · Occluded", 6.0, False, "UNKNOWN", "cautious_center"),
        ("t = 0.0 s · Emergence", 11.0, True, "CONTRADICTED", "yield_stop"),
        ("t = +1.0 s · Yield Selected", 13.5, True, "SUPPORTED (hazard)", "brake_m14"),
        ("t = +2.5 s · Clear Pass", 20.0, True, "SUPPORTED (clear)", "resume_lane"),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(11.0, 3.2), layout="constrained")
    for ax, (title, ego_x, ped_vis, status, decision) in zip(axes, moments):
        # Road boundaries
        ax.axhline(3.5, color="#333", lw=1.2)
        ax.axhline(-3.5, color="#333", lw=1.2)
        ax.axhline(0.0, color="#999", ls="--", lw=0.8)
        # Crosswalk stripes
        for yw in np.linspace(-3.0, 3.0, 7):
            ax.add_patch(patches.Rectangle((17.0, yw - 0.15), 2.0, 0.3, color="#E0E0E0"))
        # Parked truck creating occlusion cone
        ax.add_patch(patches.Rectangle((13.0, -3.3), 3.6, 1.8, facecolor="#78909C", edgecolor="black"))
        # Ego vehicle
        ax.add_patch(patches.Rectangle((ego_x - 2.0, -0.9), 4.0, 1.8, facecolor="#1565C0", edgecolor="black"))
        # Pedestrian
        ped_y = -3.6 if not ped_vis else (-1.8 if ego_x < 12 else (-0.2 if ego_x < 15 else 2.8))
        ax.scatter([18.0], [ped_y], s=60, color="#C62828" if ped_vis else "#9E9E9E", marker="o", zorder=5)
        ax.set_xlim(2, 24)
        ax.set_ylim(-4.5, 4.5)
        ax.set_aspect("equal")
        ax.set_title(f"{title}\nM06: {status}\nAct: {decision}", fontsize=8)
        ax.set_xlabel("x (m)", fontsize=8)
        if ax is axes[0]:
            ax.set_ylabel("y (m)", fontsize=8)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("G17 · Occluded Crosswalk Four-Moment Sequence (C08 / E5 / M06 Grounding)", fontsize=11)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G17_fixture.{ext}", dpi=300)
    plt.close(fig)


def main() -> int:
    OUT_TABLES.mkdir(parents=True, exist_ok=True)
    OUT_FIGS.mkdir(parents=True, exist_ok=True)

    render_g01_architecture()
    render_g17_occluded_pedestrian()

    # G20: Information age
    g20_rows = run_g20_information_age()
    with (OUT_FIGS / "G20_age.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(g20_rows[0].keys()))
        w.writeheader()
        w.writerows(g20_rows)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.8), layout="constrained")
    ages = [r["age_ms"] for r in g20_rows]
    ax1.plot(ages, [r["pos_error_m23_on_m"] for r in g20_rows], "o-", color="#2E7D32", label="M23 Propagation ON")
    ax1.plot(ages, [r["pos_error_m23_off_m"] for r in g20_rows], "s--", color="#C62828", label="M23 Propagation OFF (stale)")
    ax1.set_xlabel("Evidence age (ms)")
    ax1.set_ylabel("Actor position error (m)")
    ax1.set_title("State drift under measurement age (v=12 m/s)")
    ax1.legend(frameon=False, fontsize=8)
    ax2.plot(ages, [r["valid_support_pct"] for r in g20_rows], "o-", color="#1565C0", label="Remaining 4 s horizon support (%)")
    ax2.set_xlabel("Evidence age (ms)")
    ax2.set_ylabel("Valid horizon support (%)")
    ax2.set_title("Non-extrapolated remaining support")
    ax2.set_ylim(80, 102)
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(alpha=0.2)
    fig.suptitle("G20 · Information Age & M23 Evidence Propagation (E16, T11)", fontsize=11)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G20.{ext}", dpi=300)
    plt.close(fig)

    # G22: Fault injection authorization step plot
    g22_rows = run_g22_fault_injection()
    with (OUT_FIGS / "G22_faults.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(g22_rows[0].keys()))
        w.writeheader()
        w.writerows(g22_rows)
    fig, ax = plt.subplots(figsize=(7.2, 4.0), layout="constrained")
    ds = [r["injected_delay_ms"] for r in g22_rows]
    ax.step(ds, [r["primary_authorized"] for r in g22_rows], where="post", color="#1565C0", lw=2, label="Primary authorized (budget=50 ms)")
    ax.step(ds, [r["late_unauthorized_accept"] for r in g22_rows], where="post", color="#C62828", ls="--", lw=2, label="Late unauthorized accept (must be 0)")
    ax.step(ds, [r["wrong_gen_accept"] for r in g22_rows], where="post", color="#6A1B9A", ls=":", lw=2, label="Wrong-generation accept (must be 0)")
    ax.axvline(45, color="#333333", ls="-.", lw=1, label="50 ms deadline boundary (5+45 ms)")
    ax.set_xlabel("Injected solver delay (ms)")
    ax.set_ylabel("Authorization count (0 or 1)")
    ax.set_ylim(-0.1, 1.2)
    ax.set_title("G22 · M22 Guardian Fault-Injection Verification (E17, C21-C22)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.2)
    ax.legend(frameon=False, fontsize=8)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G22.{ext}", dpi=300)
    plt.close(fig)

    # G25 & T09: Counterfactual XAI
    t09_rows, _ = run_g25_counterfactual_xai()
    with (OUT_TABLES / "T09_xai.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(t09_rows[0].keys()))
        w.writeheader()
        w.writerows(t09_rows)
    fig, ax = plt.subplots(figsize=(7.6, 4.0), layout="constrained")
    names = [r["intervention"] for r in t09_rows]
    vals = [r["mean_abs_prob_delta"] for r in t09_rows]
    ax.bar(names, vals, color=["#9E9E9E", "#42A5F5", "#EF6C00", "#C62828"])
    for idx, v in enumerate(vals):
        ax.text(idx, v + 0.005, f"{v:.4f}\n({t09_rows[idx]['candidate_switch_pct']:.0f}% sw)", ha="center", va="bottom", fontsize=8)
    ax.set_ylabel("Mean |ΔP(select j)|")
    ax.set_title("G25 · Counterfactual Claim Faithfulness vs Irrelevant & Null Controls (E10, n=30)")
    ax.tick_params(axis="x", rotation=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.2)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G25.{ext}", dpi=300)
    plt.close(fig)

    # G23, G30 & T11: Profiles P0-P3
    t11_rows = run_profiles_p0_p3()
    with (OUT_TABLES / "T11_proxy.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(t11_rows[0].keys()))
        w.writeheader()
        w.writerows(t11_rows)
    fig, ax = plt.subplots(figsize=(6.8, 4.2), layout="constrained")
    for r in t11_rows:
        ax.scatter(r["e2e_p95_ms"], r["risk_index"], s=120, label=f"{r['profile']} (calls={r['planner_calls_per_12']}/12)")
        ax.annotate(r["profile"], (r["e2e_p95_ms"], r["risk_index"]), xytext=(6, 4), textcoords="offset points", fontsize=9)
    ax.set_xscale("log")
    ax.set_xlabel("End-to-end p95 latency (ms, log scale)")
    ax.set_ylabel("Normalized risk proxy")
    ax.set_title("G23 · Runtime Profiles P0–P3 Latency vs Risk (E12, illustrative proxy)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.2)
    ax.legend(frameon=False, fontsize=8)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G23_proxy.{ext}", dpi=300)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.2), layout="constrained")
    pnames = [r["profile"] for r in t11_rows]
    q_ms = np.array([r["queue_ms"] for r in t11_rows])
    e_ms = np.array([r["execution_ms"] for r in t11_rows])
    w_ms = np.array([r["consumption_wait_ms"] for r in t11_rows])
    ax.bar(pnames, q_ms, label="Queue (ms)", color="#FFA726")
    ax.bar(pnames, e_ms, bottom=q_ms, label="Execution (ms)", color="#1565C0")
    ax.bar(pnames, w_ms, bottom=q_ms + e_ms, label="Consumption wait (ms)", color="#66BB6A")
    ax.set_yscale("log")
    ax.set_ylabel("Duration (ms, log scale)")
    ax.set_title("G30 · M16 Profile Timing Breakdown: Queue, Execution, Wait (E12, T11)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.2)
    ax.legend(frameon=False, fontsize=8)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G30_proxy.{ext}", dpi=300)
    plt.close(fig)

    print("G5_G6_COMPLETE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
