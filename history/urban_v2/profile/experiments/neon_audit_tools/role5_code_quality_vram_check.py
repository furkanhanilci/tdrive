"""Role 5 (software_eng): AST Static Quality Audit, Security Check & Multi-Iteration RAM/VRAM Leak Profiler."""
from __future__ import annotations

import ast
import gc
import json
from pathlib import Path
import sys
import tracemalloc

ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))


def ast_static_audit() -> dict:
    swallowed_excepts = []
    god_functions = []
    insecure_calls = []
    print_counts = 0
    logging_files = 0
    total_files = 0
    total_loc = 0

    for folder in ("src", "workers", "experiments"):
        for py in sorted((ROOT / folder).rglob("*.py")):
            if "neon_audit_tools" in str(py) or "carbon" in py.name:
                continue
            total_files += 1
            txt = py.read_text(encoding="utf-8", errors="ignore")
            lines = txt.splitlines()
            total_loc += len(lines)
            rel = str(py.relative_to(ROOT))
            if "import logging" in txt:
                logging_files += 1
            try:
                tree = ast.parse(txt)
            except SyntaxError as exc:
                insecure_calls.append({"file": rel, "line": exc.lineno, "kind": "SyntaxError"})
                continue

            for node in ast.walk(tree):
                if isinstance(node, ast.ExceptHandler):
                    body = node.body
                    is_pass = len(body) == 1 and isinstance(body[0], ast.Pass)
                    if is_pass or node.type is None:
                        swallowed_excepts.append({"file": rel, "line": node.lineno, "bare": node.type is None, "pass_only": is_pass})
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    end = getattr(node, "end_lineno", node.lineno)
                    span = end - node.lineno + 1
                    if span > 150:
                        god_functions.append({"file": rel, "func": node.name, "start": node.lineno, "loc": span})
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == "print":
                        print_counts += 1
                    if isinstance(node.func, ast.Name) and node.func.id in ("eval", "exec"):
                        insecure_calls.append({"file": rel, "line": node.lineno, "kind": node.func.id})
                    if isinstance(node.func, ast.Attribute) and node.func.attr == "load":
                        # Check torch.load without weights_only=True
                        has_wo_true = any(
                            kw.arg == "weights_only" and isinstance(kw.value, ast.Constant) and kw.value.value is True
                            for kw in node.keywords
                        )
                        if isinstance(node.func.value, ast.Name) and node.func.value.id == "torch" and not has_wo_true:
                            insecure_calls.append({"file": rel, "line": node.lineno, "kind": "torch.load_weights_only_not_True"})

    return {
        "audited_files": total_files,
        "audited_loc": total_loc,
        "logging_files": logging_files,
        "print_calls": print_counts,
        "swallowed_except_count": len(swallowed_excepts),
        "swallowed_excepts": swallowed_excepts,
        "god_functions_gt_150loc": sorted(god_functions, key=lambda x: -x["loc"]),
        "insecure_or_untrusted_loads": insecure_calls,
    }


def profile_memory_and_growth() -> dict:
    """Profile RAM growth & unbounded structures over 100 iterations of FullArchitectureCarlaEngine + DecisionLog."""
    from workers.taudrive_carla_server import FullArchitectureCarlaEngine

    eng = FullArchitectureCarlaEngine()
    eng.reset("mem_test_ep1")

    req = {
        "op": "decide",
        "mode": "C8_tauDRIVE_Full",
        "sim_ns": 50_000_000,
        "deadline_ms": 50.0,
        "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 6.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": [[float(i * 2.0), 0.0, 8.0] for i in range(16)],
        "actors": [{"id": "veh_1", "kind": "vehicle", "x": 30.0, "y": 0.0, "vx": 5.0, "vy": 0.0, "visible": True, "age_ms": 20.0}],
        "signals": [{"roi": "ego_tl", "color": "green", "lane_id": "lane_ego"}],
        "faults": {},
    }

    gc.collect()
    tracemalloc.start()
    snap0 = tracemalloc.take_snapshot()
    times_ms = []
    for step in range(80):
        req["sim_ns"] = (step + 1) * 50_000_000
        resp = eng.decide(req)
        times_ms.append(resp["timings_ms"]["total"])
    snap1 = tracemalloc.take_snapshot()
    tracemalloc.stop()

    m08_audit_before_reset = len(eng.m08_adapter.audit)
    eng.reset("mem_test_ep2")
    m08_audit_after_reset = len(eng.m08_adapter.audit)

    # Measure O(N^2) slowdown in DecisionLog: first 10 steps vs last 10 steps
    first10 = sum(times_ms[:10]) / 10.0
    last10 = sum(times_ms[-10:]) / 10.0
    cur_diff_kb = sum(stat.size_diff for stat in snap1.compare_to(snap0, "lineno")) / 1024.0

    return {
        "steps_run": 80,
        "ram_growth_kb_80_steps": round(cur_diff_kb, 1),
        "first10_mean_cycle_ms": round(first10, 2),
        "last10_mean_cycle_ms": round(last10, 2),
        "cycle_time_drift_ratio": round(last10 / max(1e-6, first10), 2),
        "m08_audit_len_before_reset": m08_audit_before_reset,
        "m08_audit_len_after_reset": m08_audit_after_reset,
        "m08_audit_leaks_across_episodes": m08_audit_after_reset > 0,
    }


def main() -> int:
    report = {
        "ast_static_audit": ast_static_audit(),
        "memory_and_growth_profile": profile_memory_and_growth(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
