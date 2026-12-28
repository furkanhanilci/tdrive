#!/usr/bin/env bash
set -euo pipefail

CARLA_ROOT="/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15"
B2D_PY="/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/setup/13dcd7b1280daf08ccd3a85c608a9ffca7697b321bc3c215adb8a36370071b57/envs/Bench2Drive/bin/python"
TDRIVE_ROOT="/home/otonom/Desktop/FH/Academic/Thesis/tdrive"
TOWNS=("Town10HD_Opt" "Town01" "Town02" "Town03" "Town04" "Town05" "Town06" "Town07")

cleanup_carla() {
  pkill -9 -f "CarlaUE4-Linux-Shipping" 2>/dev/null || true
  sleep 2
}

trap cleanup_carla EXIT

first=1
for town in "${TOWNS[@]}"; do
  echo "============================================================"
  echo "STARTING ISOLATED CARLA 0.9.15 SERVER FOR TOWN: $town"
  echo "============================================================"
  cleanup_carla

  VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.json \
    "$CARLA_ROOT/CarlaUE4.sh" -RenderOffScreen -nosound -quality-level=Low -carla-rpc-port=2000 \
    > "/tmp/carla_${town}.log" 2>&1 &

  # Wait until CARLA responds cleanly (up to 90s)
  ready=0
  for i in $(seq 1 18); do
    sleep 5
    if "$B2D_PY" -c "import carla; c=carla.Client('127.0.0.1',2000); c.set_timeout(4.0); c.get_world()" >/dev/null 2>&1; then
      ready=1
      echo "CARLA_READY town=$town attempt=$i"
      break
    fi
  done
  if [ "$ready" -ne 1 ]; then
    echo "WARN: CARLA did not respond for $town, skipping"
    continue
  fi

  extra=""
  if [ "$first" -eq 1 ]; then
    extra="$extra --reset-output"
    first=0
  fi
  if [ "$town" = "Town04" ]; then
    extra="$extra --include-weather-events"
  fi

  "$B2D_PY" "$TDRIVE_ROOT/experiments/carla_real_closed_loop.py" --town "$town" $extra
done

cleanup_carla
echo "ALL_8_TOWNS_CARLA_SUITE_DONE"
