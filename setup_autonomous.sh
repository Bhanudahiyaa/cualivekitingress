#!/bin/bash
# Setup script for Autonomous Web Navigator

set -e

echo "🚀 Setting up Autonomous Web Navigator..."

# Check if running in Docker
if [ -f /.dockerenv ]; then
    echo "📦 Running in Docker container"
    DOCKER_MODE=true
else
    echo "🖥️ Running on host system"
    DOCKER_MODE=false
fi

# Install system dependencies
echo "📦 Installing system dependencies..."
if [ "$DOCKER_MODE" = true ]; then
    # Docker environment
    apt-get update
    apt-get install -y \
        ffmpeg \
        xvfb \
        x11-utils \
        wget \
        curl \
        unzip
    
    # Install Chrome
    wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | apt-key add -
    echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list
    apt-get update
    apt-get install -y google-chrome-stable
    
    # Install ChromeDriver
    CHROME_VERSION=$(google-chrome --version | cut -d " " -f3 | cut -d "." -f1)
    CHROMEDRIVER_VERSION=$(curl -s "https://chromedriver.storage.googleapis.com/LATEST_RELEASE_${CHROME_VERSION}")
    wget -O /tmp/chromedriver.zip "https://chromedriver.storage.googleapis.com/${CHROMEDRIVER_VERSION}/chromedriver_linux64.zip"
    unzip /tmp/chromedriver.zip -d /usr/local/bin/
    chmod +x /usr/local/bin/chromedriver
    
else
    # Host system
    if command -v brew &> /dev/null; then
        # macOS
        brew install ffmpeg
        brew install --cask google-chrome
        brew install chromedriver
    elif command -v apt-get &> /dev/null; then
        # Ubuntu/Debian
        sudo apt-get update
        sudo apt-get install -y ffmpeg
        wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
        echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list
        sudo apt-get update
        sudo apt-get install -y google-chrome-stable
        sudo apt-get install -y chromium-chromedriver
    else
        echo "❌ Unsupported system. Please install Chrome and ChromeDriver manually."
        exit 1
    fi
fi

# Install Python dependencies
echo "🐍 Installing Python dependencies..."
pip install -r autonomous_requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p navigation_logs/screenshots
mkdir -p /tmp/autonomous_recordings

# Set up X11 display for Docker
if [ "$DOCKER_MODE" = true ]; then
    echo "🖥️ Setting up X11 display..."
    export DISPLAY=:1
    Xvfb :1 -screen 0 1920x1080x24 &
    sleep 2
fi

# Test Chrome installation
echo "🧪 Testing Chrome installation..."
if command -v google-chrome &> /dev/null; then
    google-chrome --version
    echo "✅ Chrome installed successfully"
else
    echo "❌ Chrome installation failed"
    exit 1
fi

# Test ChromeDriver
echo "🧪 Testing ChromeDriver..."
if command -v chromedriver &> /dev/null; then
    chromedriver --version
    echo "✅ ChromeDriver installed successfully"
else
    echo "❌ ChromeDriver installation failed"
    exit 1
fi

# Test FFmpeg
echo "🧪 Testing FFmpeg..."
if command -v ffmpeg &> /dev/null; then
    ffmpeg -version | head -1
    echo "✅ FFmpeg installed successfully"
else
    echo "❌ FFmpeg installation failed"
    exit 1
fi

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "To run the autonomous navigator:"
echo "  python3 autonomous_navigator.py --target https://zineps.com --dspy-api-key YOUR_API_KEY"
echo ""
echo "Options:"
echo "  --target URL              Target website to navigate"
echo "  --max-steps N             Maximum navigation steps (default: 100)"
echo "  --max-failures N          Maximum failures before replanning (default: 10)"
echo "  --stream-key KEY          RTMP stream key (default: autonomous_nav)"
echo "  --dspy-api-key KEY        DSPy API key for AI reasoning"
echo "  --headless                Run in headless mode"
echo ""
echo "Outputs will be saved to:"
echo "  📁 navigation_logs/       All logs and screenshots"
echo "  🎥 /tmp/autonomous_navigation_full.mp4  Full recording"
echo "  📡 rtmp://127.0.0.1:1935/x/autonomous_nav  Live stream"







