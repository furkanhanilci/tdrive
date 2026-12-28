"""Download all HuggingFace model weights specified in 02_Kaynaklar.md onto DATADRIVE1,
symlink into tdrive/models/, and generate SHA-256 weights_manifest.json.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from taudrive.contracts.env_config import load_environment_config
_paths = load_environment_config()
import sys


MODELS = [
    ("traffic_light_classifier", "AutowareFoundation/traffic_light_classifier", ["M02"]),
    ("recogdrive_2b_rl", "owl10/ReCogDrive-2B-RL", ["M08"]),
    ("recogdrive_vlm_2b", "owl10/ReCogDrive-VLM-2B", ["M08"]),
    ("bench2drive_zoo", "rethinklab/Bench2DriveZoo", ["M02", "C10"]),
    ("qwen_drive_1_0_4b", "Qwen/Qwen-Drive-1.0-4B", ["M03", "M07"]),
    ("auto_e2e", "AutowareFoundation/auto_e2e", ["M04", "M05", "M18", "N9"]),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--store", default=_paths["models_store"])
    parser.add_argument("--link-dir", default=str(Path(__file__).resolve().parents[1] / "models"))
    parser.add_argument("--only", nargs="*", default=None, help="Optional subset of local names")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    store = Path(args.store)
    link_dir = Path(args.link_dir)
    store.mkdir(parents=True, exist_ok=True)
    link_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("HF_HUB_CACHE", str(store / "_hf_cache"))

    from huggingface_hub import HfApi, snapshot_download

    api = HfApi()
    manifest_path = link_dir / "weights_manifest.json"
    manifest = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.is_file()
        else {"schema_version": 1, "store": str(store), "models": {}}
    )

    selected = [m for m in MODELS if not args.only or m[0] in args.only]
    for local_name, repo_id, roles in selected:
        dest = store / local_name
        print(f"=== Downloading {repo_id} -> {dest} ===", flush=True)
        info = api.model_info(repo_id)
        revision = info.sha
        card_data = getattr(info, "card_data", None)
        license_name = getattr(card_data, "license", None) if card_data is not None else None
        snapshot_download(
            repo_id=repo_id,
            revision=revision,
            local_dir=str(dest),
            max_workers=args.workers,
        )
        link_path = link_dir / local_name
        if link_path.is_symlink() or link_path.exists():
            if link_path.is_symlink():
                link_path.unlink()
        if not link_path.exists():
            link_path.symlink_to(dest)

        # Compute SHA-256 for weight/config files (skip huge hidden cache dirs)
        files_meta = {}
        total_bytes = 0
        for fpath in sorted(dest.rglob("*")):
            if not fpath.is_file() or ".cache" in fpath.parts:
                continue
            rel = str(fpath.relative_to(dest))
            size = fpath.stat().st_size
            total_bytes += size
            # Hash all safetensors/pth/pt/onnx/bin/ckpt/json files
            if fpath.suffix.lower() in (".safetensors", ".pth", ".pt", ".onnx", ".bin", ".ckpt", ".json", ".yaml"):
                files_meta[rel] = {"size_bytes": size, "sha256": sha256_file(fpath)}
            else:
                files_meta[rel] = {"size_bytes": size}

        manifest["models"][local_name] = {
            "repo_id": repo_id,
            "revision": revision,
            "license": license_name,
            "roles": roles,
            "local_dir": str(dest),
            "symlink": str(link_path),
            "total_bytes": total_bytes,
            "file_count": len(files_meta),
            "downloaded_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "files": files_meta,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
        print(f"DONE {local_name}: {total_bytes / 1e9:.2f} GB ({len(files_meta)} files)", flush=True)

    print(f"ALL_DOWNLOADS_COMPLETE manifest={manifest_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
