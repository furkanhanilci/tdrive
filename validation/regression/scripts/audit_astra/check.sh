set -eu
export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export LD_LIBRARY_PATH="$(.venv/bin/python -c 'import taudrive._acados_init as a;print(a._LIB_DIR)'):${LD_LIBRARY_PATH:-}"
.venv/bin/python -m pytest -p no:cacheprovider -vrA $(awk -F, '/^tests\/.*test_.*py,/{print $1}' scripts/audit_astra/inventory.csv) "$@"
