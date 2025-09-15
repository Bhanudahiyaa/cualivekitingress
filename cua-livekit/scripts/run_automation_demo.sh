#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

echo "🤖 Starting CUA Desktop Web Automation Demo"
echo "============================================="

# Check if CUA container is running
if ! docker ps | grep -q "cua"; then
    echo "❌ CUA container is not running. Please start it first:"
    echo "   ./scripts/up_cua.sh"
    exit 1
fi

echo "📋 Demo will perform the following actions:"
echo "   1. Open Google and search for 'zineps.com'"
echo "   2. Navigate to https://zineps.com"
echo "   3. Explore the website by clicking on various elements"
echo "   4. Scroll through pages and interact with buttons"
echo "   5. Navigate to different pages automatically"
echo ""

# Copy the automation script to the CUA container
echo "📦 Copying automation script to CUA container..."
docker cp scripts/web_automation.py cua:/tmp/web_automation.py

# Install dependencies in the CUA container
echo "🔧 Installing dependencies in CUA container..."
docker exec -it --user root cua bash -c "
    pip install playwright selenium pyautogui opencv-python numpy || echo 'Some packages may already be installed'
    playwright install chromium || echo 'Playwright browsers may already be installed'
"

# Run the automation demo
echo "🚀 Starting automation demo..."
echo "   Watch the CUA desktop to see the automation in action!"
echo "   Press Ctrl+C to stop the demo"
echo ""

docker exec -it --user root cua python3 /tmp/web_automation.py

echo ""
echo "✅ Demo completed!"
echo "📊 Check the logs above for details about what was automated"
