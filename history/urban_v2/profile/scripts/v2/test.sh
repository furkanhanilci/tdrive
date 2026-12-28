set -eu
export PYTHONPATH=.:src OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export LD_LIBRARY_PATH="$(.venv/bin/python -c 'import taudrive._acados_init as a;print(a._LIB_DIR)'):${LD_LIBRARY_PATH:-}"
.venv/bin/python -m pytest tests -q --disable-warnings
