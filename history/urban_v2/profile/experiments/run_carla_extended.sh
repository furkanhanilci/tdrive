#!/usr/bin/env bash
set -euo pipefail

TDRIVE="/home/otonom/Desktop/FH/Academic/Thesis/tdrive"
CARLA_SH="/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15/CarlaUE4.sh"
PY38="/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/setup/13dcd7b1280daf08ccd3a85c608a9ffca7697b321bc3c215adb8a36370071b57/envs/Bench2Drive/bin/python"
CARLA_AGENTS="/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15/PythonAPI/carla"

# Ensure no stale CARLA or bridge processes exist
pkill -f "CarlaUE4-Linux-Shipping" || true
pkill -f "taudrive_carla_server.py" || true
sleep 2

# 1. Start the upgraded FULL M00-M23 TAUDRIVE server
"$TDRIVE/.venv/bin/python" "$TDRIVE/workers/taudrive_carla_server.py" 9105 > /tmp/taudrive_full_server.log 2>&1 &
SRV_PID=$!
trap 'kill $SRV_PID 2>/dev/null || true; pkill -f "CarlaUE4-Linux-Shipping" || true' EXIT

for _ in $(seq 1 30); do
  if grep -q "TAUDRIVE_FULL_M00_M23_SERVER_LISTENING" /tmp/taudrive_full_server.log 2>/dev/null; then
    break
  fi
  sleep 1
done
cat /tmp/taudrive_full_server.log

TOWNS=(Town04 Town01 Town02 Town03_Opt Town05 Town10HD_Opt Town06 Town07)
FIRST=1

for TOWN in "${TOWNS[@]}"; do
  echo "========================================================"
  echo "LAUNCHING FRESH CARLA 0.9.15 FOR TOWN: $TOWN"
  echo "========================================================"
  pkill -f "CarlaUE4-Linux-Shipping" || true
  sleep 2

  VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.json \
    "$CARLA_SH" -RenderOffScreen -nosound -quality-level=Low -carla-rpc-port=2000 \
    > "/tmp/carla_${TOWN}.log" 2>&1 &
  CARLA_PID=$!

  # Wait until RPC port 2000 responds cleanly
  READY=0
  for i in $(seq 1 20); do
    sleep 4
    if "$PY38" -c "import carla; c=carla.Client('127.0.0.1',2000); c.set_timeout(4.0); c.get_world()" >/dev/null 2>&1; then
      READY=1
      echo "CARLA RPC ready after $((i*4))s"
      break
    fi
  done
  if [ "$READY" -ne 1 ]; then
    echo "ERROR: CARLA failed to start for $TOWN"
    tail -n 30 "/tmp/carla_${TOWN}.log" || true
    kill "$CARLA_PID" 2>/dev/null || true
    continue
  fi

  EXTRA_FLAGS=""
  if [ "$FIRST" -eq 1 ]; then
    EXTRA_FLAGS="--reset-output --include-specials"
    FIRST=0
  fi

  PYTHONPATH="$CARLA_AGENTS" "$PY38" \
    "$TDRIVE/experiments/carla_extended_campaign.py" \
    --town "$TOWN" --routes 3 --steps 280 $EXTRA_FLAGS

  kill "$CARLA_PID" 2>/dev/null || true
  pkill -f "CarlaUE4-Linux-Shipping" || true
  sleep 2
done

echo "ALL_8_TOWNS_EXTENDED_CAMPAIGN_COMPLETE"
