#!/usr/bin/env bash
# Dedicated local CARLA only. Uses a private socket and owns its GPU workers.
set -euo pipefail
cd "$(dirname "$0")/../.."
name=${1:?name required}
[[ $name =~ ^[a-zA-Z0-9_-]+$ ]] || exit 2
shift
bash scripts/v2/calibrated.sh health
d=outputs/v2/$name
mkdir "$d"
export RGB_SOCKET=$d/detector.sock EVENT_DONE=$d/complete EVENT_GROUPS="$name"
export V2_RGB=${V2_RGB:-fused}
pids=()
cleanup() {
    for pid in "${pids[@]}";do kill "$pid" 2>/dev/null || true;done
}
trap cleanup EXIT
CUDA_VISIBLE_DEVICES=${VISION_GPU:-1} .venv/bin/python -u scripts/v2/detect.py >"$d/detect.log" 2>&1 &
pids+=($!)
if [[ ${VQA:-1} == 1 ]];then
    CUDA_VISIBLE_DEVICES=${VLM_GPU:-0} EVENT_WINDOW=3600 bash scripts/v2/gpu.sh qwen_drive event_vqa >"$d/events.log" 2>&1 &
    pids+=($!)
fi
for i in {1..120};do
    for pid in "${pids[@]}";do kill -0 "$pid" || { tail "$d/"*.log;exit 1; };done
    if [[ -S "$RGB_SOCKET" ]] && { [[ ${VQA:-1} != 1 ]] || grep -q '^ready' "$d/events.log"; };then
        bash scripts/v2/calibrated.sh trial "$name" "$@"
        touch "$EVENT_DONE"
        if [[ ${VQA:-1} == 1 ]];then wait "${pids[1]}";fi
        exit 0
    fi
    sleep 1
done
exit 1
