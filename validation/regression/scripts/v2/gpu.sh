set -eu
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src:vendor/Qwen-Drive-1.0/src HF_HUB_OFFLINE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
o=scripts/v2
exec envs/"$1"/bin/python "$o/$2.py"
