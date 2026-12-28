set -eu
export PYTHONPATH=.:src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export LD_LIBRARY_PATH="$(.venv/bin/python -c 'import taudrive._acados_init as a;print(a._LIB_DIR)'):${LD_LIBRARY_PATH:-}"
export CUDA_VISIBLE_DEVICES="" TAUDRIVE_CONTROL="${1:-v2}"
entry=workers/taudrive_carla_server.py
if [[ "$TAUDRIVE_CONTROL" == v2 && "${ACCEL:-0}" == 1 ]];then
  entry=scripts/v2/cpu_server.py
  sha256sum -c outputs/v2/compiled/steer.sha256
  export V2_COMPILED_STEER=1
fi
exec .venv/bin/python -u "$entry" "${2:-19520}"
