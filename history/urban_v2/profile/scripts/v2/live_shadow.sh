#!/usr/bin/env bash
# Dedicated Town04 CARLA world + running calibrated bridge required.
set -euo pipefail
cd "$(dirname "$0")/../.."
bash scripts/v2/calibrated.sh health
name=${1:?provide a fresh experiment name}
[[ $name =~ ^[a-zA-Z0-9_-]+$ ]] || exit 2
export SHADOW_DIR=outputs/v2/$name ROUTES=1
mkdir "$SHADOW_DIR"
case "${EXPERT:-flow}" in
  flow) gpu_env=qwen_drive; worker_script=qwen_shadow ;;
  diffusion) gpu_env=recogdrive; worker_script=dit_shadow ;;
  *) exit 2 ;;
esac
CUDA_VISIBLE_DEVICES="${VLM_GPU:-0}" bash scripts/v2/gpu.sh "$gpu_env" "$worker_script" >"$SHADOW_DIR/worker.log" 2>&1 &
worker=$!
trap 'kill "$worker" 2>/dev/null || true' EXIT
for i in {1..120};do
  if [[ -f "$SHADOW_DIR/ready" ]];then break;fi
  kill -0 "$worker" || { tail "$SHADOW_DIR/worker.log";exit 1; }
  sleep 1
done
test -f "$SHADOW_DIR/ready"
bash scripts/v2/calibrated.sh trial "$name" 620 1 v2 clear
wait "$worker"
trap - EXIT
test -s "$SHADOW_DIR/predictions.jsonl"
