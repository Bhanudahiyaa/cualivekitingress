#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

RECORDING_FILE=${1:? "usage: ./scripts/view_recording.sh <recording_file>"}

if [[ ! -f "$RECORDING_FILE" ]]; then
    echo "❌ Recording file not found: $RECORDING_FILE"
    echo "📁 Available recordings:"
    ls -la ./recordings/*.mp4 2>/dev/null || echo "No recordings found in ./recordings/"
    exit 1
fi

echo "🎬 Playing recording: $RECORDING_FILE"
echo "Press 'q' to quit, space to pause/resume"

# Play the recording with FFplay
$ENGINE exec -it --user root cua \
  ffplay -autoexit "$RECORDING_FILE"
