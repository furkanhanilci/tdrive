set -eu
d=outputs/v2/logs
pids=()
trap 'for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done' EXIT
for arm in v2 base;do
  if [[ $4 != *"$arm"* ]];then continue;fi
  port=${BRIDGE_PORT:-19520}; if [[ $arm == base ]];then port=19521;fi
  bash scripts/v2/server.sh "$arm" "$port" >"$d/$1.$arm" 2>&1 &
  pids+=($!)
  for i in {1..60};do grep -q LISTENING "$d/$1.$arm" && break; sleep 1; done
  grep LISTENING "$d/$1.$arm" || { tail "$d/$1.$arm";exit 1; }
done
bash scripts/v2/sim.sh campaign.py "$@"
