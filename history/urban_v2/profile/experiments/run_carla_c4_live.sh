#!/usr/bin/env bash
set -euo pipefail

TDRIVE="/home/otonom/Desktop/FH/Academic/Thesis/tdrive"
CARLA_SH="/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15/CarlaUE4.sh"
PY38="/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/setup/13dcd7b1280daf08ccd3a85c608a9ffca7697b321bc3c215adb8a36370071b57/envs/Bench2Drive/bin/python"
CARLA_AGENTS="/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15/PythonAPI/carla"
LOG_DIR="${TDRIVE}/outputs/carla_complete_logs"
mkdir -p "${LOG_DIR}"

cleanup() {
  pkill -f "taudrive_carla_server.py" 2>/dev/null || true
  pkill -f "qwen_drive_carla_worker.py" 2>/dev/null || true
  pkill -f "CarlaUE4-Linux-Shipping" 2>/dev/null || true
}
trap cleanup EXIT
cleanup
sleep 2

"${TDRIVE}/.venv/bin/python" "${TDRIVE}/workers/taudrive_carla_server.py" 9105 > "${LOG_DIR}/bridge_c4.log" 2>&1 &
for i in $(seq 1 30); do
  grep -q "TAUDRIVE_FULL_M00_M23_SERVER_LISTENING" "${LOG_DIR}/bridge_c4.log" 2>/dev/null && break
  sleep 1
done

CUDA_VISIBLE_DEVICES=1 "${TDRIVE}/envs/qwen_drive/bin/python" "${TDRIVE}/workers/qwen_drive_carla_worker.py" 9106 > "${LOG_DIR}/qwen_c4.log" 2>&1 &
for i in $(seq 1 60); do
  grep -q "QWEN_DRIVE_CARLA_WORKER_LISTENING" "${LOG_DIR}/qwen_c4.log" 2>/dev/null && break
  sleep 2
done
echo "TAUDRIVE + Qwen-Drive-1.0-4B ready for live 3-cam C4 per-town loop."

for TOWN in Town04 Town01 Town02 Town05 Town07; do
  echo "=== LIVE 3-CAM C4 FRESH CARLA: ${TOWN} ==="
  pkill -f "CarlaUE4-Linux-Shipping" 2>/dev/null || true
  sleep 2
  VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.json \
    "${CARLA_SH}" -RenderOffScreen -nosound -quality-level=Low -graphicsadapter=1 -carla-rpc-port=2000 \
    > "${LOG_DIR}/carla_c4_${TOWN}.log" 2>&1 &
  CPID=$!
  for i in $(seq 1 25); do
    sleep 4
    if "${PY38}" -c "import carla; c=carla.Client('127.0.0.1',2000); c.set_timeout(4.0); c.get_world()" >/dev/null 2>&1; then
      echo "  CARLA RPC ready (${TOWN}) after $((i*4))s"
      break
    fi
  done
  PYTHONPATH="${CARLA_AGENTS}:${TDRIVE}" "${PY38}" "${TDRIVE}/experiments/carla_complete_c01_c24_and_c4.py" --phase c4_live --town "${TOWN}"
  kill "${CPID}" 2>/dev/null || true
  pkill -f "CarlaUE4-Linux-Shipping" 2>/dev/null || true
  sleep 2
done
echo "ALL_LIVE_3CAM_C4_TOWNS_COMPLETE"
