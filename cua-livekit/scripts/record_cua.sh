#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

KEY=${1:? "usage: ./scripts/record_cua.sh <STREAM_KEY>"}
OUTPUT_DIR=${2:-"./recordings"}
FPS=${3:-1}

# Create recordings directory
mkdir -p "$OUTPUT_DIR"

# Get timestamp for unique filename
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUTPUT_FILE="$OUTPUT_DIR/cua_recording_${TIMESTAMP}.mp4"

echo "🎥 Recording CUA desktop at ${FPS} FPS..."
echo "📁 Output: $OUTPUT_FILE"
echo "🔗 Streaming to: ${RTMP_BASE}/x/${KEY}"

# Record and stream simultaneously using FFmpeg
$ENGINE exec -it --user root cua \
  ffmpeg -re -f x11grab -i :1 \
  -c:v libx264 -b:v 3M -preset veryfast \
  -r $FPS \
  -f flv -flvflags +no_duration_filesize \
  ${RTMP_BASE}/x/${KEY} \
  -c:v libx264 -b:v 2M -preset fast \
  -r $FPS \
  -y "$OUTPUT_FILE"
