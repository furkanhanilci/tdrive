set -eu
cd "$(dirname "$0")/../.."
export PYTHONPATH=.:src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/astra_atlas PYTHONDONTWRITEBYTECODE=1
d=scripts/audit_astra
bash "$d/check.sh" tests/audit_astra >"$d/final.log" 2>&1
tail -1 "$d/final.log"
for task in frames core render verify; do
 .venv/bin/python "$d/$task.py" > "$d/$task.log" 2>&1
done
