#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

echo "=== Containers ==="
$ENGINE ps --format '{{.Names}}\t{{.Status}}'

echo
echo "=== Ingress list (lk) ==="
if command -v lk >/dev/null 2>&1; then
  lk ingress list --url ${LIVEKIT_HTTP} --dev --verbose || true
else
  echo "lk not installed"
fi
