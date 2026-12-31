set -eu
export PYTHONPATH=.:src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export LD_LIBRARY_PATH="$(.venv/bin/python -c 'import taudrive._acados_init as a;print(a._LIB_DIR)'):${LD_LIBRARY_PATH:-}"
export CUDA_VISIBLE_DEVICES="" TAUDRIVE_CONTROL="${1:-v2}"
exec .venv/bin/python -u scripts/v2/bench.py "${2:-19520}"
