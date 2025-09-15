#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

KEY=${1:? "usage: ./scripts/record_rtmp.sh <STREAM_KEY>"}
FPS=${2:-1}

echo "🎥 Recording CUA desktop at ${FPS} FPS via RTMP..."
echo "🔗 RTMP URL: ${RTMP_BASE}/x/${KEY}"
echo "📊 Frame rate: ${FPS} FPS"

# Record and stream via RTMP at 1 FPS with correct resolution
$ENGINE exec -it --user root cua \
  ffmpeg -f x11grab -i :1 \
  -c:v libx264 -b:v 500k -preset ultrafast \
  -r $FPS \
  -s 1024x768 \
  -pix_fmt yuv420p \
  -f flv -flvflags +no_duration_filesize \
  -reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 2 \
  ${RTMP_BASE}/x/${KEY}
