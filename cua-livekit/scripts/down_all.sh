#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

for name in livekit-ingress livekit cua redis; do
  $ENGINE rm -f "$name" >/dev/null 2>&1 || true
done
