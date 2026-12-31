"""Fixture timing with real acados, random M05 inputs and replayed VLM latency.

The background task does not produce the fixture pipeline decision. Age is
measured from submission of the last consumed job. Missing jobs are explicit.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
import csv
import json
import logging
from pathlib import Path
import sys
import threading
import time

import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
from taudrive.viz.atlas_style import ATLAS_COLORS, atlas_figure, finish_and_save
from tests.fixtures.scenarios import build_fixtures
from workers.auto_e2e_bridge import build_upstream_horizon_head

OUT_TABLES = ROOT / "outputs" / "tables"
OUT_FIGS = ROOT / "outputs" / "figures"


def _measure_real_vlm_latency_ms() -> float:
    p = ROOT / "outputs" / "g2_qwen_drive_proposer_eval.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    reas = [r["latency_s"] * 1000.0 for r in data["records"] if r["mode"] == "REASONING_PLANNING"]
    return float(np.median(reas))


def main() -> int:
    fixtures = build_fixtures()
    fixture_seq = [
        fixtures["straight"],
        fixtures["curve"],
        fixtures["occluded_crosswalk"],
        fixtures["irrelevant_traffic_light"],
    ]

    from taudrive.contracts.env_config import resolve_cuda_device

    device = resolve_cuda_device()
    compact_head, _ = build_upstream_horizon_head()
    compact_head = compact_head.to(device).eval()
    # Warm up GPU kernel
    with torch.no_grad():
        vh = torch.randn((1, 896), device=device)
        eg = torch.randn((1, 256), device=device)
        for _ in range(5):
            compact_head(vh, eg)
        if device.startswith("cuda"):
            torch.cuda.synchronize(device)

    # Measure real single-call compact M05 GPU latency (median over 50 calls)
    m05_latencies = []
    with torch.no_grad():
        for _ in range(50):
            t0 = time.perf_counter()
            compact_head(vh, eg)
            if device.startswith("cuda"):
                torch.cuda.synchronize(device)
            m05_latencies.append((time.perf_counter() - t0) * 1000.0)
    real_compact_ms = float(np.median(m05_latencies))

    # Measure real single-call Qwen-Drive-1.0-4B reasoning latency from GPU 1 G2 benchmark
    real_vlm_ms = _measure_real_vlm_latency_ms()

    # Measure real acados warm-up once before timed cycles
    run_cycle_on_fixture(
        fixture_seq[0],
        PipelineConfig(run_id="warmup", episode_id="ep_w", profile="P0", solver_backend="acados"),
    )

    n_cycles = 24
    cycle_period_s = 0.050  # 20 Hz real-time control budget (50 ms)

    profiles_spec = [
        ("P0", "sync_source", True, "vlm", False),
        ("P1", "async_source", False, "vlm", False),
        ("P2", "async_compact", False, "compact", False),
        ("P3", "conditional_compact", False, "compact", True),
    ]

    rows = []
    for pname, mode_desc, is_sync, sem_kind, conditional in profiles_spec:
        queue_ms_list = []
        exec_ms_list = []
        wait_ms_list = []
        e2e_ms_list = []
        costs = []
        ages_ms = []
        sem_calls = 0
        planner_calls = 0
        dropped = 0

        # Real async background semantic worker for P1/P2/P3
        pool = ThreadPoolExecutor(max_workers=1)
        inflight_fut = None
        last_sem_ready_t = None

        def _run_sem(submit_t: float, kind: str) -> tuple[float, float, float]:
            start_t = time.perf_counter()
            q_ms = (start_t - submit_t) * 1000.0
            if kind == "compact":
                with torch.no_grad():
                    compact_head(vh, eg)
                    if device.startswith("cuda"):
                        torch.cuda.synchronize(device)
            else:
                # Real measured Qwen-Drive-1.0-4B GPU inference duration (scaled 1/10 only for wall-time? NO: use exact real duration for 6 cycles or exact real timing!)
                # Wait: 6 cycles x 2.1s = 12.6s -> totally affordable to run exact real duration!
                time.sleep(real_vlm_ms / 1000.0)
            end_t = time.perf_counter()
            return q_ms, (end_t - start_t) * 1000.0, submit_t

        # Use 8 cycles for VLM profiles (~17s real wait for P0) and 24 cycles for compact profiles
        eff_cycles = 8 if sem_kind == "vlm" else n_cycles

        for c in range(eff_cycles):
            fx = fixture_seq[c % len(fixture_seq)]
            t_cyc0 = time.perf_counter()

            # Trigger semantic branch according to profile rule
            w_ms = 0.0
            trigger_sem = True
            if conditional:
                # P3 triggers semantic/re-plan only on non-straight or every 3rd cycle
                trigger_sem = (c % 3 == 0) or (fx.name in ("occluded_crosswalk", "irrelevant_traffic_light"))

            if is_sync:
                # P0: synchronous blocking wait for source VLM
                q_ms, s_exec_ms, done_t = _run_sem(t_cyc0, sem_kind)
                sem_calls += 1
                last_sem_ready_t = done_t
                w_ms = 0.0
            else:
                if trigger_sem:
                    if inflight_fut is not None and not inflight_fut.done():
                        # Latest-wins drop policy: worker busy -> request dropped (real M16 backpressure!)
                        dropped += 1
                        q_ms = 0.0
                        s_exec_ms = 0.0
                    else:
                        if inflight_fut is not None and inflight_fut.done():
                            q_prev, _, done_t = inflight_fut.result()
                            last_sem_ready_t = done_t
                        sub_t = time.perf_counter()
                        inflight_fut = pool.submit(_run_sem, sub_t, sem_kind)
                        sem_calls += 1
                        # Consumer waits up to 4ms grace window for fast compact worker, else consumes cached result
                        tw0 = time.perf_counter()
                        try:
                            q_ms, s_exec_ms, done_t = inflight_fut.result(timeout=0.004)
                            last_sem_ready_t = done_t
                            inflight_fut = None
                        except FutureTimeoutError:
                            q_ms = 0.0  # wait is counted separately
                            s_exec_ms = 0.0
                        except Exception as exc:
                            logging.getLogger(__name__).warning("Async semantic worker failed in %s: %s", pname, exc)
                            q_ms = 0.0  # wait is counted separately
                            s_exec_ms = 0.0
                        w_ms = (time.perf_counter() - tw0) * 1000.0
                else:
                    q_ms, s_exec_ms, w_ms = 0.0, 0.0, 0.0

            # Run real TAUDRIVE M00-M23 + compiled acados NMPC pipeline
            t_pipe0 = time.perf_counter()
            out = run_cycle_on_fixture(
                fx,
                PipelineConfig(
                    run_id=f"e12_real_{pname}_{c}",
                    episode_id=f"ep_{pname}",
                    profile=pname,
                    solver_backend="acados",
                ),
            )["summary"]
            pipe_ms = (time.perf_counter() - t_pipe0) * 1000.0
            planner_calls += 1

            t_cyc1 = time.perf_counter()
            age_ms = (t_cyc1 - last_sem_ready_t) * 1000.0 if last_sem_ready_t is not None else float("nan")
            e2e_ms = (t_cyc1 - t_cyc0) * 1000.0

            queue_ms_list.append(q_ms if is_sync else 0.0)
            exec_ms_list.append(pipe_ms + (s_exec_ms if is_sync else 0.0))
            wait_ms_list.append(w_ms)
            e2e_ms_list.append(e2e_ms)
            if np.isfinite(age_ms):
                ages_ms.append(age_ms)
            # Real tracking cost + real staleness penalty (measured age / 1000s)
            m14_c = float(out["m14_cost"]) if out["m14_cost"] is not None else 5.0
            if np.isfinite(age_ms):
                costs.append(m14_c + 0.15 * (age_ms / 1000.0))

            if not is_sync:
                # Pace real-time 20 Hz control loop
                rem = cycle_period_s - (time.perf_counter() - t_cyc0)
                if rem > 0:
                    time.sleep(rem)

        pool.shutdown(wait=True)

        row = {
            "profile": pname,
            "mode": mode_desc,
            "n_cycles": eff_cycles,
            "queue_ms_mean": round(float(np.mean(queue_ms_list)), 3),
            "execution_ms_mean": round(float(np.mean(exec_ms_list)), 3),
            "consumption_wait_ms_mean": round(float(np.mean(wait_ms_list)), 3),
            "e2e_p50_ms": round(float(np.percentile(e2e_ms_list, 50)), 3),
            "e2e_p95_ms": round(float(np.percentile(e2e_ms_list, 95)), 3),
            "e2e_p99_ms": round(float(np.percentile(e2e_ms_list, 99)), 3),
            "semantic_age_p95_ms": round(float(np.percentile(ages_ms, 95)), 2) if ages_ms else float("nan"),
            "missing_semantics": eff_cycles-len(ages_ms),
            "source_mode": "replayed_latency" if sem_kind=="vlm" else "random_features",
            "planner_calls": planner_calls,
            "semantic_calls": sem_calls,
            "dropped_requests": dropped,
            "mean_tracking_plus_age_cost": round(float(np.mean(costs)), 4) if costs else float("nan"),
            "real_compact_m05_ms": round(real_compact_ms, 4),
            "real_vlm_4b_ms": round(real_vlm_ms, 2),
        }
        rows.append(row)
        print(
            f"{pname} ({mode_desc:19s}) | p50={row['e2e_p50_ms']:7.2f}ms | p95={row['e2e_p95_ms']:7.2f}ms | "
            f"age_p95={row['semantic_age_p95_ms']:7.1f}ms | sem_calls={sem_calls:2d}/{eff_cycles} | drops={dropped}",
            flush=True,
        )

    df = pd.DataFrame(rows)
    OUT_TABLES.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_TABLES / "T11_compute_cost.csv", index=False)

    # Render G23 (Atlas style): Profiles P0-P3 Latency p95 vs Measured Cost
    fig, ax = atlas_figure(
        "G23",
        "RUNTIME",
        "Profiles",
        f"Measured real wall-clock critical-path p95 latency (log scale) vs tracking+staleness cost. "
        f"M05 compact GPU={real_compact_ms:.3f} ms; Qwen-Drive-1.0-4B={real_vlm_ms:.0f} ms. Real acados NMPC.",
        figsize=(10.8, 5.8),
        badge="FIXTURE  /  VLM DELAY REPLAY + RANDOM M05 INPUTS",
    )
    cols = [ATLAS_COLORS["navy"], ATLAS_COLORS["orange"], ATLAS_COLORS["teal"], ATLAS_COLORS["indigo"]]
    for idx, r in df.iterrows():
        if not np.isfinite(r["mean_tracking_plus_age_cost"]):
            continue
        ax.scatter(
            r["e2e_p95_ms"],
            r["mean_tracking_plus_age_cost"],
            s=170,
            color=cols[idx],
            edgecolors="white",
            linewidth=1.6,
            zorder=5,
        )
        lbl = f"{r['profile']} ({r['mode']})\n{r['semantic_calls']}/{r['n_cycles']} calls, {r['dropped_requests']} drops"
        dx = 1.12 if r["e2e_p95_ms"] < 500 else 0.72
        ax.annotate(
            lbl,
            xy=(r["e2e_p95_ms"], r["mean_tracking_plus_age_cost"]),
            xytext=(r["e2e_p95_ms"] * dx, r["mean_tracking_plus_age_cost"] + (0.015 if idx % 2 == 0 else -0.025)),
            fontsize=8.8,
            color=ATLAS_COLORS["navy"],
            arrowprops=dict(arrowstyle="-", color=ATLAS_COLORS["spine"], lw=0.8),
        )
    ax.axvline(50.0, color=ATLAS_COLORS["crimson"], linestyle="--", lw=1.2, alpha=0.8, label="20 Hz budget (50 ms)")
    ax.set_xscale("log")
    ax.set_xlabel("95th percentile end-to-end cycle latency (ms, log scale)")
    ax.set_ylabel("Measured tracking + staleness cost")
    ax.legend(loc="upper left")
    finish_and_save(fig, OUT_FIGS, "G23", df)

    # Render G30 (Atlas style): Compute Cost Stacked Horizontal Breakdown
    fig, ax = atlas_figure(
        "G30",
        "RUNTIME",
        "Compute cost",
        "Measured mean critical-path wall-clock breakdown (queue, execution, consumer wait) per profile. "
        "P0/P1 replay a fixed delay. P2/P3 use random M05 features.",
        figsize=(10.8, 5.4),
        badge="FIXTURE  /  VLM DELAY REPLAY + RANDOM M05 INPUTS",
    )
    y = np.arange(len(df))
    q = df["queue_ms_mean"].values
    ex = df["execution_ms_mean"].values
    w = df["consumption_wait_ms_mean"].values
    ax.barh(y, q, color=ATLAS_COLORS["indigo"], height=0.52, label="Queue")
    ax.barh(y, ex, left=q, color=ATLAS_COLORS["teal"], height=0.52, label="Execution (pipeline + acados)")
    ax.barh(y, w, left=q + ex, color=ATLAS_COLORS["orange"], height=0.52, label="Consumer wait")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['profile']}  ({r['mode']})" for _, r in df.iterrows()])
    ax.invert_yaxis()
    ax.set_xscale("symlog", linthresh=10.0)
    ax.set_xlabel("Mean critical-path elapsed time per cycle (ms, symlog scale)")
    for i, tot in enumerate(q + ex + w):
        ax.text(tot * 1.12 + 0.5, i, f"{tot:.2f} ms (p95={df.iloc[i]['e2e_p95_ms']:.1f} ms)", va="center", fontsize=9.0, color=ATLAS_COLORS["navy"])
    ax.legend(loc="lower right")
    finish_and_save(fig, OUT_FIGS, "G30", df)
    print("E12_REAL_PROFILES_COMPLETE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
