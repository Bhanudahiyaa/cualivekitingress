#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh
need lk

lk ingress create \
  --url ${LIVEKIT_HTTP} \
  --dev \
  --verbose ingress.json
