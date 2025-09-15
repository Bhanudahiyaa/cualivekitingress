#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

KEY=${1:? "usage: ./scripts/receive_rtmp.sh <STREAM_KEY>"}
OUTPUT_DIR=${2:-"./recordings"}
FPS=${3:-1}

# Create recordings directory
mkdir -p "$OUTPUT_DIR"

# Get timestamp for unique filename
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUTPUT_FILE="$OUTPUT_DIR/cua_recording_${TIMESTAMP}.mp4"

echo "📥 Receiving RTMP stream and recording..."
echo "🔗 RTMP URL: ${RTMP_BASE}/x/${KEY}"
echo "📁 Output: $OUTPUT_FILE"
echo "📊 Frame rate: ${FPS} FPS"

# Receive RTMP stream and save as MP4
ffmpeg -i ${RTMP_BASE}/x/${KEY} \
  -c:v libx264 -b:v 1M -preset fast \
  -r $FPS \
  -y "$OUTPUT_FILE"
