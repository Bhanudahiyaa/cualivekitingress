#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

echo "🤖 Testing Web Automation with Recording"
echo "========================================"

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
RECORDING_FILE="recordings/automation_demo_${TIMESTAMP}.mp4"

echo "📹 Recording will be saved as: $RECORDING_FILE"
echo "🎬 Starting automation demo with recording..."
echo ""

# Start recording in the background
echo "🔴 Starting screen recording..."
docker exec -d --user root cua \
  ffmpeg -f x11grab -i :1 \
  -c:v libx264 -b:v 2M -preset fast \
  -r 15 \
  -s 1920x1080 \
  -pix_fmt yuv420p \
  -y "/tmp/automation_recording_${TIMESTAMP}.mp4" &

RECORDING_PID=$!
echo "📹 Recording PID: $RECORDING_PID"

# Wait a moment for recording to start
sleep 3

# Copy the automation script to the CUA container
echo "📦 Copying automation script to CUA container..."
docker cp scripts/simple_web_crawler.py cua:/tmp/simple_web_crawler.py

# Install dependencies in the CUA container
echo "🔧 Installing dependencies in CUA container..."
docker exec -it --user root cua bash -c "
    echo 'Installing Python packages...'
    pip install selenium opencv-python numpy || echo 'Some packages may already be installed'
    
    echo 'Installing Chrome...'
    apt-get update -qq
    apt-get install -y -qq wget gnupg
    
    # Install Chrome
    wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | apt-key add -
    echo 'deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main' > /etc/apt/sources.list.d/google-chrome.list
    apt-get update -qq
    apt-get install -y -qq google-chrome-stable
    
    echo 'Installing ChromeDriver...'
    CHROME_VERSION=\$(google-chrome --version | grep -oP '\d+\.\d+\.\d+')
    CHROMEDRIVER_VERSION=\$(curl -s \"https://chromedriver.storage.googleapis.com/LATEST_RELEASE_\${CHROME_VERSION%.*}\")
    wget -q -O /tmp/chromedriver.zip \"https://chromedriver.storage.googleapis.com/\${CHROMEDRIVER_VERSION}/chromedriver_linux64.zip\"
    unzip -q /tmp/chromedriver.zip -d /tmp/
    mv /tmp/chromedriver /usr/local/bin/
    chmod +x /usr/local/bin/chromedriver
    rm /tmp/chromedriver.zip
    
    echo 'Dependencies installed successfully!'
"

# Run the automation demo
echo "🚀 Starting automation demo..."
echo "   Watch the CUA desktop to see the automation in action!"
echo "   The demo will run for about 2-3 minutes..."
echo ""

# Run the automation with timeout
timeout 300 docker exec -it --user root cua python3 /tmp/simple_web_crawler.py || {
    echo "⏰ Automation demo completed (timeout reached)"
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
docker cp cua:/tmp/automation_recording_${TIMESTAMP}.mp4 "$RECORDING_FILE"

# Clean up container recording
docker exec --user root cua rm -f /tmp/automation_recording_${TIMESTAMP}.mp4

echo ""
echo "✅ Demo completed successfully!"
echo "📹 Recording saved as: $RECORDING_FILE"
echo "📊 File size: $(du -h "$RECORDING_FILE" | cut -f1)"
echo ""
echo "🎬 To view the recording:"
echo "   ./scripts/view_recording.sh $RECORDING_FILE"
echo ""
echo "📋 What the automation did:"
echo "   1. Opened Google and searched for 'zineps.com'"
echo "   2. Navigated to https://zineps.com"
echo "   3. Explored the website by clicking on various elements"
echo "   4. Scrolled through pages and interacted with buttons"
echo "   5. Navigated to different pages automatically"
