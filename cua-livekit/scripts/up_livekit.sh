#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh
need "$ENGINE"

export LIVEKIT_CONFIG="$(cat livekit-server-config-resolved.yaml)"

$ENGINE run -d \
  -p ${LIVEKIT_RANGE}:${LIVEKIT_RANGE} \
  -e LIVEKIT_CONFIG="$LIVEKIT_CONFIG" \
  --name livekit \
  --network kasm-rtc-network \
  docker.io/livekit/livekit-server \
  --dev \
  --bind 0.0.0.0
