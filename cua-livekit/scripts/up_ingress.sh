#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh
need "$ENGINE"

export INGRESS_CONFIG_BODY="$(cat ingress-config.yaml)"

$ENGINE run -it --rm \
  -e INGRESS_CONFIG_BODY="$INGRESS_CONFIG_BODY" \
  -p ${RTMP_PORT}:1935 \
  -p ${INGRESS_HTTP_PORT}:8080 \
  --name livekit-ingress \
  docker.io/livekit/ingress
