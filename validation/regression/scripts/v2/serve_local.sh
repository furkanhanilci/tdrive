#!/usr/bin/env bash
# Local research bridge. No CARLA world or vehicle is started by this script.
set -euo pipefail
cd "$(dirname "$0")/../.."
sha256sum -c outputs/v2/profile.sha256
export ACCEL=1
exec bash scripts/v2/server.sh v2 "${1:-19522}"
