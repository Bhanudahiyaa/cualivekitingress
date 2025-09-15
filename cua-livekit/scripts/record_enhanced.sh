#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

OUTPUT_DIR=${1:-"./recordings"}
FPS=${2:-30}
QUALITY=${3:-"high"}  # low, medium, high, ultra
DURATION=${4:-0}      # 0 = unlimited, otherwise seconds

# Create recordings directory
mkdir -p "$OUTPUT_DIR"

# Get timestamp for unique filename
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUTPUT_FILE="$OUTPUT_DIR/cua_recording_${TIMESTAMP}.mp4"
ABSOLUTE_OUTPUT_FILE=$(pwd)/$OUTPUT_FILE

# Create the file first so it exists
touch "$OUTPUT_FILE"

# Quality settings
case $QUALITY in
    "low")
        BITRATE="1M"
        PRESET="ultrafast"
        ;;
    "medium")
        BITRATE="3M"
        PRESET="fast"
        ;;
    "high")
        BITRATE="5M"
        PRESET="medium"
        ;;
    "ultra")
        BITRATE="10M"
        PRESET="slow"
        ;;
    *)
        BITRATE="3M"
        PRESET="fast"
        ;;
esac

echo "🎥 Recording CUA desktop..."
echo "📁 Output: $OUTPUT_FILE"
echo "⚙️  Quality: $QUALITY (${BITRATE}, ${PRESET})"
echo "🎬 FPS: $FPS"
echo "⏱️  Duration: $([ "$DURATION" = "0" ] && echo "Unlimited" || echo "${DURATION}s")"
echo "Press Ctrl+C to stop recording"

# Build FFmpeg command
FFMPEG_CMD="ffmpeg -f x11grab -i :1 -c:v libx264 -b:v $BITRATE -preset $PRESET -r $FPS"

# Add duration if specified
if [ "$DURATION" != "0" ]; then
    FFMPEG_CMD="$FFMPEG_CMD -t $DURATION"
fi

# Add output file
FFMPEG_CMD="$FFMPEG_CMD -y \"$ABSOLUTE_OUTPUT_FILE\""

# Record with enhanced settings
$ENGINE exec -it --user root cua bash -c "$FFMPEG_CMD"

echo "✅ Recording completed: $OUTPUT_FILE"
echo "📊 File size: $(du -h "$OUTPUT_FILE" | cut -f1)"
