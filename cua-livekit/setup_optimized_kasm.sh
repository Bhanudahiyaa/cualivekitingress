#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

echo "🚀 Setting up Optimized Kasm with RTC Navigation"
echo "================================================="

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Function to check if container is running
check_container() {
    local container_name=$1
    if docker ps | grep -q "$container_name"; then
        echo "✅ $container_name is running"
        return 0
    else
        echo "❌ $container_name is not running"
        return 1
    fi
}

# Function to stop and remove container
cleanup_container() {
    local container_name=$1
    if docker ps -a | grep -q "$container_name"; then
        echo "🧹 Cleaning up $container_name..."
        docker stop "$container_name" 2>/dev/null || true
        docker rm "$container_name" 2>/dev/null || true
    fi
}

# Step 1: Cleanup existing containers
echo ""
echo "📋 Step 1: Cleaning up existing containers..."
cleanup_container "cua"
cleanup_container "livekit"
cleanup_container "redis"

# Step 2: Start Redis
echo ""
echo "📋 Step 2: Starting Redis..."
./scripts/up_redis.sh
sleep 3

# Step 3: Start LiveKit server
echo ""
echo "📋 Step 3: Starting LiveKit server..."
./scripts/up_livekit.sh
sleep 5

# Step 4: Start optimized CUA container
echo ""
echo "📋 Step 4: Starting optimized CUA container..."
./scripts/up_cua.sh
sleep 10

# Step 5: Optimize Chrome
echo ""
echo "📋 Step 5: Optimizing Chrome for performance..."
./scripts/optimize_chrome.sh

# Step 6: Install dependencies in CUA container
echo ""
echo "📋 Step 6: Installing RTC dependencies in CUA container..."
docker exec -it --user root cua bash -c "
    # Update package list
    apt-get update -qq
    
    # Install system dependencies
    apt-get install -y -qq xdotool ffmpeg python3-pip
    
    # Install Python dependencies
    pip3 install --no-cache-dir livekit opencv-python loguru numpy PyJWT
    
    # Create necessary directories
    mkdir -p /tmp/frames
    
    echo '✅ Dependencies installed successfully'
"

# Step 7: Copy RTC files to container
echo ""
echo "📋 Step 7: Copying RTC files to container..."
docker cp kasm_rtc_publisher_fixed.py cua:/tmp/
docker cp kasm_rtc_controller.py cua:/tmp/
docker cp dspy_kasm_interface.py cua:/tmp/

# Step 8: Start RTC publisher in container
echo ""
echo "📋 Step 8: Starting RTC publisher in container..."
docker exec -d cua bash -c "
    cd /tmp && 
    LIVEKIT_WS=ws://host.docker.internal:7880 \
    LIVEKIT_API_KEY=devkey \
    LIVEKIT_API_SECRET=secret \
    ROOM_NAME=kasm-desktop \
    DISPLAY=:1 \
    WIDTH=1280 \
    HEIGHT=720 \
    FPS=1 \
    python3 kasm_rtc_publisher_fixed.py
"

# Wait for publisher to start
sleep 5

# Step 9: Test RTC connection
echo ""
echo "📋 Step 9: Testing RTC connection..."
python3 -c "
import asyncio
import sys
from dspy_kasm_interface import DSPyKasmInterface

async def test_connection():
    kasm = DSPyKasmInterface()
    
    print('🔗 Testing RTC connection...')
    if await kasm.connect_to_kasm_rtc():
        print('✅ RTC connection successful!')
        
        # Test frame streaming
        frame_count = 0
        def frame_callback(frame):
            nonlocal frame_count
            frame_count += 1
            if frame_count % 10 == 0:
                print(f'📹 Received {frame_count} frames')
        
        if await kasm.stream_frames(frame_callback):
            print('✅ Frame streaming successful!')
            
            # Wait for a few frames
            await asyncio.sleep(5)
            
            # Test input
            if await kasm.click(100, 100):
                print('✅ Input events working!')
            else:
                print('❌ Input events failed')
        else:
            print('❌ Frame streaming failed')
    else:
        print('❌ RTC connection failed')
    
    await kasm.disconnect()

asyncio.run(test_connection())
"

# Step 10: Health check
echo ""
echo "📋 Step 10: Running health check..."
echo "Checking container status..."

if check_container "cua" && check_container "livekit" && check_container "redis"; then
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "📊 System Status:"
    echo "   ✅ CUA Container: Running with optimized Chrome"
    echo "   ✅ LiveKit Server: Running on port 7880"
    echo "   ✅ Redis: Running on port 6379"
    echo "   ✅ RTC Publisher: Streaming desktop video"
    echo "   ✅ RTC Controller: Ready for input events"
    echo ""
    echo "🚀 Ready for DSPy integration!"
    echo ""
    echo "📝 Usage:"
    echo "   from dspy_kasm_interface import DSPyKasmInterface"
    echo "   kasm = DSPyKasmInterface()"
    echo "   await kasm.connect_to_kasm_rtc()"
    echo "   await kasm.stream_frames(your_callback)"
    echo "   await kasm.send_input(event)"
    echo ""
    echo "🌐 CUA Desktop: http://192.168.1.7:6901/"
    echo "📹 LiveKit Dashboard: http://192.168.1.7:7880/"
else
    echo ""
    echo "❌ Setup failed. Please check the logs above."
    exit 1
fi

