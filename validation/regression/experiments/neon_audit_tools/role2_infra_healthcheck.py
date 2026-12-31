"""Role 2 (sim_infra): Multi-Environment, GPU/CUDA, acados, Permissions, Pins & Determinism Healthcheck."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
SPEC_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/TAUDRIVE_Entegrasyon")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def check_envs() -> dict:
    env_cfg = json.loads((ROOT / "configs" / "environment.json").read_text(encoding="utf-8"))
    envs = {
        "main_venv": env_cfg["venv_python"],
        **env_cfg.get("isolated_model_envs", {}),
        **env_cfg.get("benchmark_envs", {}),
    }
    out = {}
    for name, py_path in envs.items():
        p = Path(py_path)
        if not p.exists():
            out[name] = {"exists": False, "path": py_path}
            continue
        res = subprocess.run([str(p), "-c", "import sys; print(sys.version.split()[0])"], capture_output=True, text=True, timeout=15)
        out[name] = {
            "exists": True,
            "python": res.stdout.strip() if res.returncode == 0 else None,
            "rc": res.returncode,
            "err": res.stderr.strip()[-200:] if res.returncode != 0 else "",
        }
    return out


def check_gpu_acados_permissions() -> dict:
    import torch
    env_cfg = json.loads((ROOT / "configs" / "environment.json").read_text(encoding="utf-8"))
    acados_dir = Path(env_cfg["acados_source_dir"])
    libacados = acados_dir / "lib" / "libacados.so"
    t_renderer = acados_dir / "bin" / "t_renderer"
    maps_dir = ROOT / "experiments" / "g0_maps"
    maplocks_dir = maps_dir / ".maplocks"
    carla_maps = Path(env_cfg["carla_root"]) / "CarlaUE4" / "Content" / "Carla" / "Maps"
    umap_names = sorted(p.stem for p in carla_maps.glob("*.umap")) if carla_maps.is_dir() else []

    gpu_info = {"cuda_available": torch.cuda.is_available(), "device_count": torch.cuda.device_count()}
    if torch.cuda.is_available():
        gpu_info["devices"] = []
        for idx in range(torch.cuda.device_count()):
            free_b, tot_b = torch.cuda.mem_get_info(idx)
            gpu_info["devices"].append({
                "idx": idx,
                "name": torch.cuda.get_device_name(idx),
                "free_gb": round(free_b / 1e9, 2),
                "total_gb": round(tot_b / 1e9, 2),
            })

    return {
        "gpu": gpu_info,
        "libacados_exists": libacados.is_file(),
        "t_renderer_exists": t_renderer.is_file(),
        "g0_maps_exists": maps_dir.exists(),
        "g0_maps_writable": os.access(maps_dir, os.W_OK) if maps_dir.exists() else False,
        "maplocks_exists": maplocks_dir.exists(),
        "maplocks_writable": os.access(maplocks_dir, os.W_OK) if maplocks_dir.exists() else False,
        "carla_installed_umaps": umap_names,
    }


def check_hardcoded_paths_and_carla_determinism() -> dict:
    hardcoded_hits: dict[str, int] = {}
    carla_seed_checks: dict[str, dict] = {}
    pat = re.compile(r"(/home/otonom|/media/otonom)")

    for folder in ("src", "workers", "experiments"):
        for py in sorted((ROOT / folder).rglob("*.py")):
            if "neon_audit_tools" in str(py):
                continue
            txt = py.read_text(encoding="utf-8", errors="ignore")
            n = len(pat.findall(txt))
            if n:
                hardcoded_hits[str(py.relative_to(ROOT))] = n
            if "carla" in py.name and folder == "experiments":
                carla_seed_checks[str(py.relative_to(ROOT))] = {
                    "synchronous_mode": "synchronous_mode = True" in txt,
                    "fixed_delta_seconds": "fixed_delta_seconds" in txt,
                    "tm_seed_set": "set_random_device_seed" in txt,
                    "graceful_sync_restore": "synchronous_mode = False" in txt,
                    "python_rng_seeded": ("random.seed(" in txt or "default_rng(" in txt),
                }
    return {
        "files_with_hardcoded_user_paths": len(hardcoded_hits),
        "top_hardcoded_files": sorted(hardcoded_hits.items(), key=lambda kv: -kv[1])[:12],
        "carla_determinism_checks": carla_seed_checks,
    }


def check_vendor_pins() -> dict:
    pins = json.loads((SPEC_ROOT / "05_Sablonlar" / "source_pins.json").read_text(encoding="utf-8"))
    if "repositories" in pins:
        items = [(r["name"], r["commit"]) for r in pins["repositories"]]
    else:
        items = [(k, v["commit"]) for k, v in pins.items() if isinstance(v, dict)]
    mismatches = []
    matched = 0
    for name, sha in items:
        d = ROOT / "vendor" / name
        if not (d / ".git").exists():
            mismatches.append((name, "not_cloned"))
            continue
        res = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True)
        head = res.stdout.strip()
        if head.startswith(sha[:12]):
            matched += 1
        else:
            mismatches.append((name, f"expected={sha[:12]} actual={head[:12]}"))
    return {"total": len(items), "matched": matched, "mismatches": mismatches}


def check_determinism_repeat() -> dict:
    from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
    from tests.fixtures.scenarios import build_fixtures

    fx = build_fixtures()["curve"]
    cfg = PipelineConfig(run_id="infra_det", episode_id="ep_det", solver_backend="acados", seed=0)
    r1 = run_cycle_on_fixture(fx, cfg)["summary"]
    r2 = run_cycle_on_fixture(fx, cfg)["summary"]
    diffs = {k: (r1[k], r2[k]) for k in r1 if k != "m16_wait_wall_s" and r1[k] != r2[k]}
    return {"deterministic_exact_match": len(diffs) == 0, "diffs": diffs}


def main() -> int:
    report = {
        "envs": check_envs(),
        "gpu_acados_permissions": check_gpu_acados_permissions(),
        "hardcoded_and_carla": check_hardcoded_paths_and_carla_determinism(),
        "vendor_pins": check_vendor_pins(),
        "pipeline_determinism": check_determinism_repeat(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
