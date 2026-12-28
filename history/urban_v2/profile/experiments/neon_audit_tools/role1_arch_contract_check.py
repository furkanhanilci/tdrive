"""Role 1 (architect): Automated Call-Graph, Contract Invariant & Live Bypass Audit."""
from __future__ import annotations

import ast
import importlib
import json
from pathlib import Path
import sys

ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))


def check_circular_imports() -> dict:
    src_root = ROOT / "src" / "taudrive"
    graph: dict[str, set[str]] = {}
    for py in sorted(src_root.rglob("*.py")):
        rel = py.relative_to(ROOT / "src").with_suffix("")
        mod = ".".join(rel.parts)
        if mod.endswith(".__init__"):
            mod = mod[:-9]
        tree = ast.parse(py.read_text(encoding="utf-8"))
        deps: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith("taudrive"):
                        deps.add(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.level > 0:
                    pkg_parts = mod.split(".")[:-node.level]
                    target = ".".join(pkg_parts + ([node.module] if node.module else []))
                else:
                    target = node.module
                if target.startswith("taudrive"):
                    deps.add(target)
        graph[mod] = deps

    # DFS cycle detection
    cycles: list[list[str]] = []
    visited: set[str] = set()
    stack: list[str] = []

    def dfs(u: str) -> None:
        visited.add(u)
        stack.append(u)
        for v in sorted(graph.get(u, ())):
            if v in stack:
                cycles.append(stack[stack.index(v):] + [v])
            elif v not in visited and v in graph:
                dfs(v)
        stack.pop()

    for node in sorted(graph):
        if node not in visited:
            dfs(node)
    return {"module_count": len(graph), "cycles": cycles}


def check_live_carla_causal_wiring() -> dict:
    """Verify whether M05, M07, M08, M10, M11, M12, M13, M16 actually drive M14 in taudrive_carla_server.py."""
    srv_path = ROOT / "workers" / "taudrive_carla_server.py"
    txt = srv_path.read_text(encoding="utf-8")
    lines = txt.splitlines()

    def _find_lines(needle: str) -> list[int]:
        return [i + 1 for i, ln in enumerate(lines) if needle in ln]

    return {
        "m16_schedule_called_live": "scheduler.schedule(" in txt or ".schedule(" in txt,
        "m16_profile_instantiated_lines": _find_lines("self.m16_profile ="),
        "m13_accepted_ref_overwritten_by_polyline_lines": _find_lines("track_poses = _rollout_along_polyline(ego_poly, ego_v, ref_v"),
        "m14_warm_start_none_lines": _find_lines("warm_start=None"),
        "m08_audit_cleared_in_reset": "self.m08_adapter.audit.clear()" in txt,
        "c3_kinematic_mpc_implemented": '"C3_Kinematic_MPC"' in txt and "kinematic_mpc" in txt.lower(),
        "c3_kinematic_mpc_docstring_claimed": "C3_Kinematic_MPC" in txt,
        "m03_hardcoded_claim_drafts_lines": _find_lines("m03.ClaimDraft("),
        "tiny_hwc_stub_lines": _find_lines("_TINY_HWC"),
        "m22_expiry_clamped_lines": _find_lines("min(expires_ns - 1_000_000"),
    }


def check_pipeline_profile_wiring() -> dict:
    """Verify whether pipeline.py honors P1/P2/P3 profile configs or forces P0."""
    pipe_path = ROOT / "src" / "taudrive" / "runtime" / "pipeline.py"
    txt = pipe_path.read_text(encoding="utf-8")
    lines = txt.splitlines()
    forced_p0 = [i + 1 for i, ln in enumerate(lines) if 'm16.Profile(name="P0"' in ln]
    compact_untrained = [i + 1 for i, ln in enumerate(lines) if "m05.CompactHead(" in ln]
    return {
        "pipeline_forces_p0_lines": forced_p0,
        "pipeline_compact_worker_untrained_lines": compact_untrained,
        "pipeline_passes_m22_alternative": "alternative=" in txt,
    }


def check_m16_p3_conditional_plan_reuse() -> dict:
    """Test whether M16 Scheduler preserves valid cached plan on P3 when plan_required=False."""
    from concurrent.futures import Future
    from taudrive.runtime import scheduler as m16

    class ImmediateBackend:
        def submit(self, _svc, fn):
            f = Future()
            f.set_result(fn())
            return f

    now_wall = [0.0]
    sched = m16.Scheduler(
        ImmediateBackend(),
        {"compact": lambda req: f"sem_{req.generation}", "plan": lambda req: f"plan_{req.generation}"},
        run_id="r1", split="val", source_version="v1", tolerances={"age_s": 0.5},
        clock=lambda: now_wall[0],
    )
    prof = m16.Profile(
        "P3",
        (
            m16.Service("compact", depth=2, max_age=0.5, period=0.1, deadline=0.08),
            m16.Service("plan", depth=2, max_age=0.5, period=0.1, deadline=0.2, conditional=True),
        ),
        policy="edf",
    )
    now_wall[0] = 1.0
    r1 = sched.schedule(m16.Observation(sim_time=1.0, plan_required=True), prof)
    now_wall[0] = 1.1
    r2 = sched.schedule(m16.Observation(sim_time=1.1, plan_required=False), prof)
    return {
        "cycle1_plan_value": r1.results["plan"].value,
        "cycle1_plan_missing": r1.results["plan"].missing,
        "cycle2_plan_required_false_value": r2.results["plan"].value,
        "cycle2_plan_required_false_missing": r2.results["plan"].missing,
        "cycle2_plan_reason": r2.results["plan"].reason,
        "bug_discards_valid_cached_plan": (r2.results["plan"].value is None and r2.results["plan"].reason == "not_requested"),
    }


def check_vlm_inference_mode() -> dict:
    """Verify whether VLM scripts do true autoregressive generation vs teacher-forcing."""
    files = [
        "experiments/e2_navsim_real_camera_qwen_drive.py",
        "experiments/e2_navsim_real_camera_recogdrive.py",
        "experiments/e11_t12_internvl2b.py",
        "experiments/e11_t12_qwendrive_vlm.py",
        "workers/qwen_drive_carla_worker.py",
    ]
    out = {}
    for rel in files:
        txt = (ROOT / rel).read_text(encoding="utf-8")
        out[rel] = {
            "has_torch_no_grad": "torch.no_grad()" in txt or "torch.inference_mode()" in txt,
            "calls_model_run_or_chat": any(k in txt for k in ("model.run(", "vlm.chat(", "action_head.get_action(")),
            "has_ego_spd_rule_override": "if ego_spd < 0.8" in txt,
        }
    return out


def main() -> int:
    report = {
        "circular_imports": check_circular_imports(),
        "live_carla_causal_wiring": check_live_carla_causal_wiring(),
        "pipeline_profile_wiring": check_pipeline_profile_wiring(),
        "m16_p3_conditional_plan_reuse": check_m16_p3_conditional_plan_reuse(),
        "vlm_inference_check": check_vlm_inference_mode(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
