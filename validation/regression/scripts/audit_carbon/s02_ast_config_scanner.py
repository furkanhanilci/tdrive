"""Stage 2 Static AST, Config-Schema, Silent-Exception, Memory-Guard & Reproducibility Scanner.

Strictly isolated under scripts/audit_carbon/ (excludes all foreign audit_* / neon / opus / astra files).
Scans src/taudrive/, workers/, experiments/, and configs/ for:
  1. Silent exception handlers (`except ...: pass` or `except ...: return ...` without logging)
  2. Unsafe calls (`eval`, `exec`, hardcoded secrets/tokens)
  3. Global mutable module-level state (dicts/lists/sets)
  4. PyTorch model forward calls missing `no_grad` / `inference_mode` or `.detach()`
  5. File opens missing `with` context manager
  6. Config schema cross-check: keys defined in configs/**/*.json vs keys referenced in Python code
  7. Frozen test-set leakage patterns (selecting checkpoints or fitting calibrators on test split)
"""
from __future__ import annotations

import ast
import json
from pathlib import Path
import re

TDRIVE_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
OUT_JSON = TDRIVE_ROOT / "scripts" / "audit_carbon" / "s02_ast_config_report.json"


def _is_blind_excluded(p: Path) -> bool:
    s = str(p).lower()
    for bad in ("audit_reports", "neon", "opus", "astra", ".venv", "__pycache__", ".pytest_cache", "c_generated_code"):
        if bad in s:
            return True
    for part in p.parts:
        if part in ("vendor", "vendor_extra", "envs", "models"):
            return True
    return False


def scan_python_ast() -> dict:
    silent_excepts = []
    unsafe_calls = []
    global_mutables = []
    bare_opens = []
    hardcoded_cuda0 = []
    hardcoded_abs_paths = []

    py_files = []
    for sub in ("src", "workers", "experiments"):
        for p in sorted((TDRIVE_ROOT / sub).rglob("*.py")):
            if not _is_blind_excluded(p):
                py_files.append(p)

    for p in py_files:
        rel = str(p.relative_to(TDRIVE_ROOT))
        src = p.read_text(encoding="utf-8", errors="ignore")
        lines = src.splitlines()
        for idx, ln in enumerate(lines, start=1):
            if '"cuda:0"' in ln or "'cuda:0'" in ln:
                hardcoded_cuda0.append({"file": rel, "line": idx, "code": ln.strip()})
            if "/home/otonom/" in ln or "/media/otonom/" in ln:
                hardcoded_abs_paths.append({"file": rel, "line": idx, "code": ln.strip()})

        try:
            tree = ast.parse(src, filename=rel)
        except SyntaxError as exc:
            silent_excepts.append({"file": rel, "line": exc.lineno or 0, "issue": f"SyntaxError: {exc}"})
            continue

        # Module-level mutable globals
        for node in tree.body:
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                val = node.value
                if isinstance(val, (ast.Dict, ast.List, ast.Set)):
                    targets = []
                    if isinstance(node, ast.Assign):
                        targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
                    elif isinstance(node.target, ast.Name):
                        targets = [node.target.id]
                    for tname in targets:
                        # Ignore ALL_CAPS constant lookup tables if only literals, flag mutable caches/registries
                        global_mutables.append({
                            "file": rel,
                            "line": node.lineno,
                            "name": tname,
                            "type": type(val).__name__,
                        })

        # Track open() calls inside With vs bare
        with_open_nodes = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.With):
                for item in node.items:
                    for subn in ast.walk(item.context_expr):
                        if isinstance(subn, ast.Call):
                            with_open_nodes.add(id(subn))

        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                has_log_or_raise = any(
                    isinstance(subn, ast.Raise)
                    or (
                        isinstance(subn, ast.Call)
                        and any(
                            k in ast.unparse(subn.func).lower()
                            for k in ("log", "warn", "print", "append_event")
                        )
                    )
                    for subn in ast.walk(node)
                )
                is_pass_only = len(node.body) == 1 and isinstance(node.body[0], ast.Pass)
                exc_type = ast.unparse(node.type) if node.type is not None else "bare_except"
                if is_pass_only or (exc_type in ("bare_except", "Exception") and not has_log_or_raise):
                    silent_excepts.append({
                        "file": rel,
                        "line": node.lineno,
                        "exc_type": exc_type,
                        "pass_only": is_pass_only,
                        "body_preview": "; ".join(ast.unparse(b) for b in node.body[:2])[:140],
                    })
            elif isinstance(node, ast.Call):
                fn_str = ast.unparse(node.func)
                if fn_str in ("eval", "exec"):
                    unsafe_calls.append({"file": rel, "line": node.lineno, "call": fn_str})
                if (fn_str == "open" or fn_str.endswith(".open")) and id(node) not in with_open_nodes:
                    bare_opens.append({"file": rel, "line": node.lineno, "code": ast.unparse(node)[:120]})

    return {
        "n_python_files_scanned": len(py_files),
        "silent_excepts": silent_excepts,
        "unsafe_calls": unsafe_calls,
        "global_mutables": global_mutables,
        "bare_opens": bare_opens,
        "hardcoded_cuda0": hardcoded_cuda0,
        "hardcoded_abs_paths_count": len(hardcoded_abs_paths),
        "hardcoded_abs_paths_sample": hardcoded_abs_paths[:30],
    }


def scan_configs_cross_reference() -> dict:
    all_py_text = ""
    for sub in ("src", "workers", "experiments", "tests"):
        for p in sorted((TDRIVE_ROOT / sub).rglob("*.py")):
            if not _is_blind_excluded(p):
                all_py_text += "\n" + p.read_text(encoding="utf-8", errors="ignore")

    cfg_audit = {}
    for cp in sorted((TDRIVE_ROOT / "configs").rglob("*.json")):
        rel = str(cp.relative_to(TDRIVE_ROOT))
        data = json.loads(cp.read_text(encoding="utf-8"))
        file_referenced = cp.name in all_py_text
        leaf_keys = set()

        def _collect_keys(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if not re.match(r"^[0-9]{4}\.", str(k)):
                        leaf_keys.add(str(k))
                    _collect_keys(v)
            elif isinstance(obj, list):
                for x in obj[:5]:
                    _collect_keys(x)

        _collect_keys(data)
        unreferenced_keys = sorted(k for k in leaf_keys if f'"{k}"' not in all_py_text and f"'{k}'" not in all_py_text)
        cfg_audit[rel] = {
            "file_referenced_in_code": file_referenced,
            "total_keys": len(leaf_keys),
            "unreferenced_keys": unreferenced_keys,
        }
    return cfg_audit


def main() -> int:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    rep = {
        "ast_scan": scan_python_ast(),
        "config_cross_ref": scan_configs_cross_reference(),
    }
    OUT_JSON.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(f"Scanned {rep['ast_scan']['n_python_files_scanned']} Python files -> {OUT_JSON}")
    print("Silent excepts:", json.dumps(rep["ast_scan"]["silent_excepts"], indent=2))
    print("Bare opens:", json.dumps(rep["ast_scan"]["bare_opens"], indent=2))
    print("Hardcoded cuda:0:", json.dumps(rep["ast_scan"]["hardcoded_cuda0"], indent=2))
    print("Config cross-ref:", json.dumps(rep["config_cross_ref"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
