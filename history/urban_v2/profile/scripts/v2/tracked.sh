#!/usr/bin/env bash
# Separate experimental bridge for visual object evidence, not the default profile.
set -euo pipefail
cd "$(dirname "$0")/../.."
export BRIDGE_PORT=${BRIDGE_PORT:-19526} TAUDRIVE_TRACE_RGB=1 V2_RGB=tracks
case "${1:-health}" in
    serve|health) exec bash scripts/v2/calibrated.sh "${1:-health}" ;;
    run) shift; exec bash scripts/v2/vision.sh "$@" ;;
    *) echo "use serve, health or run" >&2; exit 2;;
esac
