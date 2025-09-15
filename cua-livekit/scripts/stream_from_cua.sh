#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

KEY=${1:? "usage: ./scripts/stream_from_cua.sh <STREAM_KEY>"}

$ENGINE exec -it --user root cua \
  ffmpeg -re -f x11grab -i :1 \
  -c:v libx264 -b:v 3M -preset veryfast \
  -f flv -flvflags +no_duration_filesize \
  ${RTMP_BASE}/x/${KEY}
