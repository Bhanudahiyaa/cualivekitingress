#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

RECORDINGS_DIR=${1:-"./recordings"}

echo "📁 Recordings in: $RECORDINGS_DIR"
echo "=================================="

if [[ ! -d "$RECORDINGS_DIR" ]]; then
    echo "❌ Recordings directory not found: $RECORDINGS_DIR"
    exit 1
fi

# List recordings with details
ls -lah "$RECORDINGS_DIR"/*.mp4 2>/dev/null | while read -r line; do
    echo "$line"
done

echo ""
echo "🎬 To view a recording:"
echo "   ./scripts/view_recording.sh <recording_file>"
echo ""
echo "📊 To get recording info:"
echo "   ffprobe <recording_file>"
