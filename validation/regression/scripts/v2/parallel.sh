set -eu
o=outputs/v2
export PYTHONPATH=.:src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TOTAL=$2
py=$(python3 -c "import json;print(json.load(open('configs/environment.json'))['benchmark_envs']['$1'])")
for ((i=0;i<TOTAL;i++));do
 INDEX=$i "$py" scripts/v2/score.py "$1" >"$o/logs/$1.$3.$i" 2>&1 &
done
wait
