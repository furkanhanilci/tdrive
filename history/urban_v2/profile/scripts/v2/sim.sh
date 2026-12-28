set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
root=$(python3 -c 'import json;print(json.load(open("configs/environment.json"))["carla_root"])')
py=$(python3 -c 'import json;print(json.load(open("configs/environment.json"))["benchmark_envs"]["Bench2Drive"])')
export PYTHONPATH=.:src:$root/PythonAPI/carla
export V2_PORT=${V2_PORT:-26280}
if [[ $1 == sim ]]; then
 export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.json
 if [[ ${NO_GRAPHICS:-0} == 1 ]]; then
  exec timeout 1800 "$root/CarlaUE4/Binaries/Linux/CarlaUE4-Linux-Shipping" CarlaUE4 -nullrhi -nosound -carla-rpc-port=$V2_PORT
 fi
 exec timeout 3600 "$root/CarlaUE4/Binaries/Linux/CarlaUE4-Linux-Shipping" CarlaUE4 /Game/Carla/Maps/Town04 -RenderOffScreen -nosound -quality-level=Low -carla-rpc-port=$V2_PORT
fi
exec "$py" -u scripts/v2/"$@"
