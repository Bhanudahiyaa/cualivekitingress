#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

echo "🚀 Starting Live Stream from CUA Desktop..."

# Generate a unique room name
ROOM_NAME="cua-desktop-$(date +%s)"
STREAM_KEY="stream-$(date +%s)"

echo "📺 Room: $ROOM_NAME"
echo "🔑 Stream Key: $STREAM_KEY"

# Create room and ingress automatically
echo "🏠 Creating room and ingress..."
lk room create --dev --name "$ROOM_NAME" || true

# Create ingress for this room
echo "📡 Creating ingress..."
cat > /tmp/ingress_config.json <<EOF
{
  "name": "CUA Desktop Stream",
  "roomName": "$ROOM_NAME",
  "participantIdentity": "cua-desktop",
  "participantName": "CUA Desktop",
  "enableTranscoding": true
}
EOF

INGRESS_OUTPUT=$(lk ingress create --dev /tmp/ingress_config.json)

# Extract stream key from output
STREAM_KEY=$(echo "$INGRESS_OUTPUT" | grep "Stream Key:" | awk '{print $NF}')
echo "🔑 Using Stream Key: $STREAM_KEY"

# Start FFmpeg streaming
echo "🎥 Starting video stream..."
$ENGINE exec -it --user root cua \
  ffmpeg -f x11grab -i :1 \
  -c:v libx264 -b:v 500k -preset ultrafast \
  -r 1 \
  -s 1024x768 \
  -pix_fmt yuv420p \
  -f flv -flvflags +no_duration_filesize \
  -reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 2 \
  rtmp://192.168.1.7:1935/x/$STREAM_KEY

echo "✅ Stream ended"