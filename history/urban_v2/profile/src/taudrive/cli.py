"""Command-line interface for running TAUDRIVE integration checks and pipelines."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="taudrive", description="TAUDRIVE integration & runtime CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run-fixtures", help="Run all 4 canonical integration fixtures end-to-end")
    run_p.add_argument("--profile", default="P0", choices=["P0", "P1", "P2", "P3"])
    run_p.add_argument("--solver", default="casadi", choices=["shooting", "casadi", "acados"])
    run_p.add_argument("--selector", default="heuristic", choices=["heuristic", "learned"])
    run_p.add_argument("--out", default="runs/e2e_fixtures", help="Output directory")

    env_p = sub.add_parser("doctor", help="Check installed dependencies, GPU, acados, and vendor pins")
    env_p.add_argument("--json", action="store_true", dest="as_json")

    args = parser.parse_args(argv)
    if args.command == "doctor":
        return _cmd_doctor(as_json=args.as_json)
    if args.command == "run-fixtures":
        return _cmd_run_fixtures(args.profile, args.solver, args.selector, Path(args.out))
    return 1


def _cmd_doctor(as_json: bool = False) -> int:
    import importlib.util

    pkgs = [
        "numpy", "scipy", "pandas", "matplotlib", "pyarrow", "sklearn",
        "pydantic", "filterpy", "casadi", "acados_template", "torch",
        "torchvision", "tensordict", "torchrl", "stable_baselines3",
        "sb3_contrib", "transformers", "diffusers", "timm", "hydra", "cv2",
    ]
    report = {
        "python": sys.version.split()[0],
        "packages": {p: importlib.util.find_spec(p) is not None for p in pkgs},
    }
    try:
        import torch
        report["cuda_available"] = torch.cuda.is_available()
        report["cuda_device_count"] = torch.cuda.device_count()
        report["torch_version"] = torch.__version__
    except Exception as exc:
        report["cuda_error"] = str(exc)

    if as_json:
        print(json.dumps(report, indent=2))
    else:
        missing = [k for k, v in report["packages"].items() if not v]
        print(f"Python {report['python']} | CUDA={report.get('cuda_available')} ({report.get('cuda_device_count')} GPUs)")
        print(f"Packages installed: {len(pkgs) - len(missing)}/{len(pkgs)}")
        if missing:
            print("Missing:", ", ".join(missing))
    return 0


def _cmd_run_fixtures(profile: str, solver: str, selector: str, out_root: Path) -> int:
    # Ensure tests/fixtures is importable
    root = Path(__file__).resolve().parents[3]
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from tests.fixtures.scenarios import build_fixtures

    fixtures = build_fixtures()
    summaries = {}
    for name, fixture in fixtures.items():
        cfg = PipelineConfig(
            run_id=f"e2e_{name}_{profile}_{solver}",
            episode_id=f"ep_{name}",
            profile=profile,
            selector_mode=selector,
            solver_backend=solver,
        )
        res = run_cycle_on_fixture(fixture, cfg, output_dir=out_root / name)
        summaries[name] = res["summary"]
    print(json.dumps(summaries, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
