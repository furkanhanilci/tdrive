#!/usr/bin/env bash
set -euo pipefail

TDRIVE="/home/otonom/Desktop/FH/Academic/Thesis/tdrive"
CARLA_SH="/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15/CarlaUE4.sh"
PY38="/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/setup/13dcd7b1280daf08ccd3a85c608a9ffca7697b321bc3c215adb8a36370071b57/envs/Bench2Drive/bin/python"
CARLA_AGENTS="/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15/PythonAPI/carla"

pkill -f "CarlaUE4-Linux-Shipping" || true
pkill -f "taudrive_carla_server.py" || true
sleep 2

"$TDRIVE/.venv/bin/python" "$TDRIVE/workers/taudrive_carla_server.py" 9105 > /tmp/taudrive_bal.log 2>&1 &
SRV_PID=$!
trap 'kill $SRV_PID 2>/dev/null || true; pkill -f "CarlaUE4-Linux-Shipping" || true' EXIT

for _ in $(seq 1 30); do
  if grep -q "TAUDRIVE_FULL_M00_M23_SERVER_LISTENING" /tmp/taudrive_bal.log 2>/dev/null; then
    break
  fi
  sleep 1
done

for PHASE in town04_balance town07_refresh; do
  echo "========================================================"
  echo "LAUNCHING FRESH CARLA FOR PHASE: $PHASE"
  echo "========================================================"
  pkill -f "CarlaUE4-Linux-Shipping" || true
  sleep 2

  VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.json \
    "$CARLA_SH" -RenderOffScreen -nosound -quality-level=Low -carla-rpc-port=2000 \
    > "/tmp/carla_${PHASE}.log" 2>&1 &
  CARLA_PID=$!

  for i in $(seq 1 20); do
    sleep 4
    if "$PY38" -c "import carla; c=carla.Client('127.0.0.1',2000); c.set_timeout(4.0); c.get_world()" >/dev/null 2>&1; then
      echo "CARLA RPC ready after $((i*4))s"
      break
    fi
  done

  PYTHONPATH="$CARLA_AGENTS" "$PY38" "$TDRIVE/experiments/carla_balance_all_methods.py" --phase "$PHASE"
  kill "$CARLA_PID" 2>/dev/null || true
  pkill -f "CarlaUE4-Linux-Shipping" || true
  sleep 2
done

"$TDRIVE/.venv/bin/python" "$TDRIVE/experiments/render_atlas_carla_and_master_pdf.py"
echo "ALL_METHODS_BALANCED_AND_ATLAS_REBUILT"
