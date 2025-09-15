#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

RECORDINGS_DIR="./recordings"
ACTION=${1:-"list"}

case $ACTION in
    "list")
        echo "📁 Available Recordings:"
        echo "========================"
        if [ -d "$RECORDINGS_DIR" ] && [ "$(ls -A $RECORDINGS_DIR 2>/dev/null)" ]; then
            ls -lah "$RECORDINGS_DIR"/*.mp4 2>/dev/null | while read -r line; do
                echo "$line"
            done
        else
            echo "No recordings found in $RECORDINGS_DIR"
        fi
        ;;
    
    "view")
        RECORDING_FILE=${2:-""}
        if [ -z "$RECORDING_FILE" ]; then
            echo "❌ Please specify a recording file"
            echo "Usage: $0 view <recording_file>"
            echo "Available recordings:"
            $0 list
            exit 1
        fi
        
        if [[ ! -f "$RECORDING_FILE" ]]; then
            echo "❌ Recording file not found: $RECORDING_FILE"
            exit 1
        fi
        
        echo "🎬 Playing recording: $RECORDING_FILE"
        echo "Press 'q' to quit, space to pause/resume, arrow keys to seek"
        
        # Play the recording with FFplay
        $ENGINE exec -it --user root cua \
          ffplay -autoexit "$RECORDING_FILE"
        ;;
    
    "info")
        RECORDING_FILE=${2:-""}
        if [ -z "$RECORDING_FILE" ]; then
            echo "❌ Please specify a recording file"
            echo "Usage: $0 info <recording_file>"
            exit 1
        fi
        
        if [[ ! -f "$RECORDING_FILE" ]]; then
            echo "❌ Recording file not found: $RECORDING_FILE"
            exit 1
        fi
        
        echo "📊 Recording Information:"
        echo "========================"
        echo "File: $RECORDING_FILE"
        echo "Size: $(du -h "$RECORDING_FILE" | cut -f1)"
        
        # Get video info using ffprobe
        $ENGINE exec -it --user root cua \
          ffprobe -v quiet -print_format json -show_format -show_streams "$RECORDING_FILE" | \
          python3 -c "
import json, sys
data = json.load(sys.stdin)
if 'streams' in data:
    video_stream = next((s for s in data['streams'] if s['codec_type'] == 'video'), None)
    if video_stream:
        print(f'Duration: {float(video_stream.get(\"duration\", 0)):.2f} seconds')
        print(f'Resolution: {video_stream.get(\"width\", \"?\")}x{video_stream.get(\"height\", \"?\")}')
        print(f'FPS: {video_stream.get(\"r_frame_rate\", \"?\")}')
        print(f'Codec: {video_stream.get(\"codec_name\", \"?\")}')
        print(f'Bitrate: {video_stream.get(\"bit_rate\", \"?\")} bps')
"
        ;;
    
    "delete")
        RECORDING_FILE=${2:-""}
        if [ -z "$RECORDING_FILE" ]; then
            echo "❌ Please specify a recording file"
            echo "Usage: $0 delete <recording_file>"
            exit 1
        fi
        
        if [[ ! -f "$RECORDING_FILE" ]]; then
            echo "❌ Recording file not found: $RECORDING_FILE"
            exit 1
        fi
        
        echo "🗑️  Deleting recording: $RECORDING_FILE"
        read -p "Are you sure? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm "$RECORDING_FILE"
            echo "✅ Recording deleted"
        else
            echo "❌ Deletion cancelled"
        fi
        ;;
    
    "cleanup")
        DAYS=${2:-7}
        echo "🧹 Cleaning up recordings older than $DAYS days..."
        find "$RECORDINGS_DIR" -name "*.mp4" -type f -mtime +$DAYS -delete
        echo "✅ Cleanup completed"
        ;;
    
    "record")
        QUALITY=${2:-"high"}
        FPS=${3:-30}
        DURATION=${4:-0}
        
        echo "🎥 Starting enhanced recording..."
        echo "Quality: $QUALITY, FPS: $FPS, Duration: $([ "$DURATION" = "0" ] && echo "Unlimited" || echo "${DURATION}s")"
        
        ./scripts/record_simple.sh "$RECORDINGS_DIR" "$FPS" "$DURATION"
        ;;
    
    *)
        echo "📹 Recording Management Tool"
        echo "============================"
        echo "Usage: $0 <action> [options]"
        echo ""
        echo "Actions:"
        echo "  list                    - List all recordings"
        echo "  view <file>             - Play a recording"
        echo "  info <file>             - Show recording information"
        echo "  delete <file>           - Delete a recording"
        echo "  cleanup [days]          - Delete recordings older than N days (default: 7)"
        echo "  record [quality] [fps] [duration] - Start recording"
        echo ""
        echo "Quality options: low, medium, high, ultra"
        echo "Duration: 0 = unlimited, otherwise seconds"
        echo ""
        echo "Examples:"
        echo "  $0 list"
        echo "  $0 record high 30 60    # Record for 60 seconds at high quality, 30 FPS"
        echo "  $0 view recordings/cua_recording_20250110_123456.mp4"
        echo "  $0 info recordings/cua_recording_20250110_123456.mp4"
        ;;
esac
