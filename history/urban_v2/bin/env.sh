#!/usr/bin/env bash
set -euo pipefail
BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export BASE PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PY="$BASE/../tdrive/.venv/bin/python"
carla_root=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["carla_root"])' "$BASE/frozen/configs/environment.json")
export CPY="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["benchmark_envs"]["Bench2Drive"])' "$BASE/frozen/configs/environment.json")"
cd "$BASE/profile"
export PYTHONPATH="$BASE:$BASE/profile:$BASE/profile/src:$carla_root/PythonAPI/carla"
export RGB_SOCKET="$BASE/data/p1ssd.sock"
export CARLA_PORT="${CARLA_PORT:-28740}"
[[ "$CARLA_PORT" =~ ^(28740|28750|28760|28770|28780|28790)$ ]] || exit 21
