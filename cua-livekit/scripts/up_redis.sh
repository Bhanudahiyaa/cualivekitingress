#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh
need "$ENGINE"

$ENGINE run -d --name redis \
  -p ${REDIS_PORT}:${REDIS_PORT} \
  --network kasm-rtc-network \
  redis:latest

echo "Redis running on ${REDIS_HOST}:${REDIS_PORT}"
