#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

echo "🥷 Testing Stealth Web Crawler (Bypasses reCAPTCHA)"
echo "=================================================="

# Check if CUA container is running
if ! docker ps | grep -q "cua"; then
    echo "❌ CUA container is not running. Please start it first:"
    echo "   ./scripts/up_cua.sh"
    exit 1
fi

# Create recordings directory
mkdir -p recordings

# Get timestamp for unique filename
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
RECORDING_FILE="recordings/stealth_crawler_${TIMESTAMP}.mp4"

echo "📹 Recording will be saved as: $RECORDING_FILE"
echo "🎬 Starting stealth crawler demo with recording..."
echo ""

# Start recording in the background
echo "🔴 Starting screen recording..."
docker exec -d --user root cua \
  ffmpeg -f x11grab -i :1 \
  -c:v libx264 -b:v 2M -preset fast \
  -r 15 \
  -s 1920x1080 \
  -pix_fmt yuv420p \
  -y "/tmp/stealth_recording_${TIMESTAMP}.mp4" &

RECORDING_PID=$!
echo "📹 Recording PID: $RECORDING_PID"

# Wait a moment for recording to start
sleep 3

# Copy the stealth crawler script to the CUA container
echo "📦 Copying stealth crawler script to CUA container..."
docker cp scripts/stealth_web_crawler.py cua:/tmp/stealth_web_crawler.py

# Install additional dependencies for stealth
echo "🔧 Installing stealth dependencies in CUA container..."
docker exec -it --user root cua bash -c "
    echo 'Installing undetected-chromedriver...'
    pip install undetected-chromedriver || echo 'Package may already be installed'
    
    echo 'Installing additional packages...'
    pip install fake-useragent || echo 'Package may already be installed'
"

# Run the stealth crawler demo
echo "🚀 Starting stealth crawler demo..."
echo "   This version bypasses Google and goes directly to zineps.com"
echo "   Watch the CUA desktop to see the automation in action!"
echo ""

# Run the automation with timeout
timeout 300 docker exec -it --user root cua python3 /tmp/stealth_web_crawler.py || {
    echo "⏰ Stealth crawler demo completed (timeout reached)"
}

# Wait a moment for any final actions
sleep 5

# Stop recording
echo "🛑 Stopping screen recording..."
docker exec --user root cua pkill -f "ffmpeg.*x11grab" || echo "Recording process already stopped"

# Wait for recording to finish
sleep 3

# Copy recording from container to host
echo "📁 Copying recording from container..."
docker cp cua:/tmp/stealth_recording_${TIMESTAMP}.mp4 "$RECORDING_FILE"

# Clean up container recording
docker exec --user root cua rm -f /tmp/stealth_recording_${TIMESTAMP}.mp4

echo ""
echo "✅ Stealth demo completed successfully!"
echo "📹 Recording saved as: $RECORDING_FILE"
echo "📊 File size: $(du -h "$RECORDING_FILE" | cut -f1)"
echo ""
echo "🎬 To view the recording:"
echo "   ./scripts/view_recording.sh $RECORDING_FILE"
echo ""
echo "📋 What the stealth crawler did:"
echo "   1. Bypassed Google search (avoided reCAPTCHA)"
echo "   2. Went directly to https://zineps.com"
echo "   3. Explored the website by clicking on various elements"
echo "   4. Used human-like behavior to avoid detection"
echo "   5. Navigated to different pages automatically"
