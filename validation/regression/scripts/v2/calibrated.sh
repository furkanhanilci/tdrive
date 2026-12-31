#!/usr/bin/env bash
# Local CPU bridge and repeatable CARLA experiments with the same profile.
set -euo pipefail
cd "$(dirname "$0")/../.."
sha256sum -c outputs/v2/profile.sha256
sha256sum -c outputs/v2/calibrated.sha256
export ACCEL=1 TAUDRIVE_PREVIEW=calibrated FIRST=1
export BRIDGE_PORT=${BRIDGE_PORT:-19523}
case "${1:-serve}" in
  serve) exec bash scripts/v2/server.sh v2 "$BRIDGE_PORT" ;;
  health) exec python3 scripts/v2/health.py "$BRIDGE_PORT" Calibrated ;;
  trial) shift; python3 scripts/v2/health.py "$BRIDGE_PORT" Calibrated; exec bash scripts/v2/sim.sh campaign.py "$@" ;;
  *) exit 2 ;;
esac
