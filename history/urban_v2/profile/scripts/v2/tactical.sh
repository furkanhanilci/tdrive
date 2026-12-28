#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
sha256sum --quiet -c outputs/v2/vision/tactical.sha256
export TAUDRIVE_TACTICAL=1 BRIDGE_PORT=${BRIDGE_PORT:-19529} V2_PORT=${V2_PORT:-26780}
exec bash scripts/v2/tracked.sh "$@"
