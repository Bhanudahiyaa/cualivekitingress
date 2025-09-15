#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

OUTPUT_DIR=${1:-"./recordings"}
FPS=${2:-1}

# Create recordings directory
mkdir -p "$OUTPUT_DIR"

# Get timestamp for unique filename
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUTPUT_FILE="$OUTPUT_DIR/cua_recording_${TIMESTAMP}.mp4"

echo "🎥 Recording CUA desktop at ${FPS} FPS..."
echo "📁 Output: $OUTPUT_FILE"

# Record locally at 1 FPS
$ENGINE exec -it --user root cua \
  ffmpeg -f x11grab -i :1 \
  -c:v libx264 -b:v 1M -preset fast \
  -r $FPS \
  -y "$OUTPUT_FILE"
