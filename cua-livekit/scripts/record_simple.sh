#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

OUTPUT_DIR=${1:-"./recordings"}
FPS=${2:-30}
DURATION=${3:-0}

# Create recordings directory
mkdir -p "$OUTPUT_DIR"

# Get timestamp for unique filename
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUTPUT_FILE="$OUTPUT_DIR/cua_recording_${TIMESTAMP}.mp4"

echo "🎥 Recording CUA desktop..."
echo "📁 Output: $OUTPUT_FILE"
echo "🎬 FPS: $FPS"
echo "⏱️  Duration: $([ "$DURATION" = "0" ] && echo "Unlimited" || echo "${DURATION}s")"
echo "Press Ctrl+C to stop recording"

# Build FFmpeg command
FFMPEG_CMD="ffmpeg -f x11grab -i :1 -c:v libx264 -b:v 3M -preset fast -r $FPS"

# Add duration if specified
if [ "$DURATION" != "0" ]; then
    FFMPEG_CMD="$FFMPEG_CMD -t $DURATION"
fi

# Add output file
FFMPEG_CMD="$FFMPEG_CMD -y /tmp/recording_${TIMESTAMP}.mp4"

# Record with enhanced settings
$ENGINE exec -it --user root cua bash -c "$FFMPEG_CMD"

# Copy the file from container to host
$ENGINE cp cua:/tmp/recording_${TIMESTAMP}.mp4 "$OUTPUT_FILE"

# Clean up the temporary file in container
$ENGINE exec -it --user root cua rm -f /tmp/recording_${TIMESTAMP}.mp4

echo "✅ Recording completed: $OUTPUT_FILE"
echo "📊 File size: $(du -h "$OUTPUT_FILE" | cut -f1)"
