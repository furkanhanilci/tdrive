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

echo "[1/4] Starting TAUDRIVE M00-M23 acados server (port 9105)..."
"${TDRIVE}/.venv/bin/python" "${TDRIVE}/workers/taudrive_carla_server.py" 9105 > "${LOG_DIR}/bridge.log" 2>&1 &
for i in $(seq 1 30); do
  if grep -q "TAUDRIVE_FULL_M00_M23_SERVER_LISTENING" "${LOG_DIR}/bridge.log" 2>/dev/null; then
    echo "  TAUDRIVE server ready."
    break
  fi
  sleep 1
done

echo "[2/4] Starting LIVE 3-Camera Qwen-Drive-1.0-4B Worker on GPU 1 (port 9106)..."
CUDA_VISIBLE_DEVICES=1 "${TDRIVE}/envs/qwen_drive/bin/python" "${TDRIVE}/workers/qwen_drive_carla_worker.py" 9106 > "${LOG_DIR}/qwen_worker.log" 2>&1 &
for i in $(seq 1 60); do
  if grep -q "QWEN_DRIVE_CARLA_WORKER_LISTENING" "${LOG_DIR}/qwen_worker.log" 2>/dev/null; then
    echo "  Qwen-Drive-1.0-4B worker ready on GPU 1."
    break
  fi
  sleep 2
done

for PHASE in c01_c24_town04 c13_town03 c4_live; do
  echo "========================================================"
  echo "[3/4] LAUNCHING FRESH CARLA 0.9.15 FOR PHASE: ${PHASE}"
  echo "========================================================"
  pkill -f "CarlaUE4-Linux-Shipping" 2>/dev/null || true
  sleep 2

  VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.json \
    "${CARLA_SH}" -RenderOffScreen -nosound -quality-level=Low -graphicsadapter=1 -carla-rpc-port=2000 \
    > "${LOG_DIR}/carla_${PHASE}.log" 2>&1 &
  CARLA_PID=$!

  for i in $(seq 1 25); do
    sleep 4
    if "${PY38}" -c "import carla; c=carla.Client('127.0.0.1',2000); c.set_timeout(4.0); c.get_world()" >/dev/null 2>&1; then
      echo "  CARLA RPC ready after $((i*4))s"
      break
    fi
  done

  PYTHONPATH="${CARLA_AGENTS}:${TDRIVE}" "${PY38}" "${TDRIVE}/experiments/carla_complete_c01_c24_and_c4.py" --phase "${PHASE}"
  kill "${CARLA_PID}" 2>/dev/null || true
  pkill -f "CarlaUE4-Linux-Shipping" 2>/dev/null || true
  sleep 2
done

echo "[4/4] COMPLETE C01-C24 + LIVE C4 CAMPAIGN FINISHED!"
