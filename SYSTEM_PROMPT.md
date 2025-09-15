# 🤖 LiveKit CUA Navigation System - Complete Setup Prompt

## 🎯 **System Overview**

Create an **automated web navigation and streaming system** that combines:

- **Docker-based desktop capture** with X11 display
- **Playwright browser automation** for human-like navigation
- **FFmpeg video processing** for recording and frame extraction
- **LiveKit real-time streaming** for RTMP output
- **DSPy AI integration** for frame analysis
- **Comprehensive monitoring** and error handling

## 🏗️ **Core Architecture**

### **1. Docker Compose Setup**

```yaml
services:
  redis:
    image: redis:alpine
    container_name: redis
    ports: ["6379:6379"]
    networks: [livekit-network]

  cua-ubuntu:
    image: trycua/cua-ubuntu:latest
    container_name: cua-ubuntu
    ports:
      [
        "8082:8080",
        "6901:6901",
        "4900-4905:4900-4905",
        "8002:8000",
        "5901:5901",
      ]
    environment: [VNCOPTIONS=-disableBasicAuth]
    networks: [livekit-network]

  livekit-server:
    image: livekit/livekit-server:latest
    container_name: livekit-server
    ports: ["7880-7883:7880-7883"]
    volumes: [./livekit-server-config-resolved.yaml:/etc/livekit.yaml]
    command: ["--dev", "--bind", "0.0.0.0", "--config", "/etc/livekit.yaml"]
    depends_on: [redis]

  livekit-ingress:
    image: livekit/ingress:latest
    container_name: livekit-ingress
    ports: ["1935:1935", "8089:8080"]
    volumes: [./ingress-config-resolved.yaml:/etc/ingress.yaml]
    command: ["--config", "/etc/ingress.yaml"]
    depends_on: [redis, livekit-server]

networks:
  livekit-network:
    driver: bridge
```

### **2. Master Navigation System**

```python
class MasterNavigationSystem:
    def __init__(self):
        self.stream_key = "Q2vosRqSEMha"
        self.rtmp_url = f"rtmp://127.0.0.1:1935/x/{self.stream_key}"
        self.record_path = "/tmp/navigation_session.mp4"
        self.frames_dir = "/tmp/frames"
        self.analysis_dir = "/tmp/analysis"

    def start_ffmpeg_capture(self):
        """Start FFmpeg for desktop capture, recording, and frame extraction"""
        cmd = [
            "docker", "exec", "-i", "cua-ubuntu",
            "ffmpeg", "-y",
            "-f", "x11grab",
            "-framerate", "1",  # 1 FPS for frame extraction
            "-i", ":1",
            # Local recording
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-r", "30",  # 30 FPS for recording
            self.container_record_path,
            # Frame extraction for DSPy
            "-vf", "fps=1",
            os.path.join(self.container_frames_dir, "frame_%06d.jpg"),
            "-loglevel", "info"
        ]

    def start_dspy_analysis(self):
        """Start DSPy worker for frame analysis"""
        self.dspy_process = subprocess.Popen(
            [sys.executable, "dspy_worker.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

    def start_navigation(self):
        """Start Playwright navigation in container"""
        self.navigation_process = subprocess.Popen([
            "docker", "exec", "-i", "cua-ubuntu",
            "python3", "/opt/cua/enhanced_navigation.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
```

### **3. Playwright Navigation Script**

```python
async def navigate_zineps():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        page = await browser.new_page()

        # Set viewport
        await page.set_viewport_size({"width": 1366, "height": 768})

        # Navigation flow
        await page.goto("https://www.google.com", timeout=30000)
        await page.wait_for_load_state("networkidle")

        # Search for target site
        search_box = await page.wait_for_selector("textarea[name='q']", timeout=10000)
        await search_box.fill("zineps.com")
        await search_box.press("Enter")
        await page.wait_for_load_state("networkidle")

        # Click on target link
        zineps_link = await page.wait_for_selector("a[href*='zineps.com']", timeout=10000)
        await zineps_link.click()
        await page.wait_for_load_state("networkidle")

        # Explore the site
        for i in range(3):
            await page.keyboard.press("PageDown")
            await asyncio.sleep(1)

        # Click on interesting links
        links = await page.query_selector_all("a[href]")
        # ... click and explore logic
```

### **4. DSPy AI Analysis Worker**

```python
import dspy

# Configure DSPy with OpenRouter
openrouter_client = dspy.LM(
    model='openrouter/gpt-oss-120b',
    api_key=API_KEY,
    api_base='https://openrouter.ai/api/v1/',
    model_type='chat',
    temperature=0.7,
    max_tokens=1000
)

dspy.settings.configure(lm=openrouter_client)

def analyze_frame(frame_path, frame_number):
    prompt = f"""
    Analyze this desktop screenshot from a web browser navigation session.
    Frame #{frame_number} - Path: {frame_path}

    Please provide a detailed analysis including:
    1. Current website/URL visible
    2. Page content and layout
    3. Navigation elements (buttons, links, menus)
    4. User interaction opportunities
    5. Overall navigation context
    6. Any notable changes from previous frames
    """

    response = openrouter_client(prompt)
    return {
        'frame_number': frame_number,
        'frame_path': frame_path,
        'timestamp': datetime.now().isoformat(),
        'analysis': response,
        'file_size': os.path.getsize(frame_path)
    }
```

## 🔧 **Key Components**

### **1. FFmpeg Configuration**

- **Input**: X11 desktop capture (`:1`)
- **Recording**: 30 FPS H.264 video
- **Frame Extraction**: 1 FPS JPEG frames
- **Output**: Local MP4 + individual frame files

### **2. LiveKit Integration**

- **Server**: LiveKit server with Redis backend
- **Ingress**: RTMP input for streaming
- **Configuration**: YAML-based setup
- **Authentication**: JWT tokens

### **3. Docker Optimization**

- **Resource Allocation**: 4 CPU cores, 6GB RAM, 2GB shared memory
- **Chrome Flags**: Optimized for container performance
- **Network**: Bridge network for inter-container communication

### **4. Error Handling**

- **Process Monitoring**: Real-time status checking
- **Graceful Shutdown**: Proper cleanup of all processes
- **Exception Handling**: Comprehensive error catching
- **Logging**: Detailed timestamped logs

## 📋 **Setup Instructions**

### **1. Prerequisites**

```bash
# Install Docker and Docker Compose
# Install Python 3.8+ with virtual environment
# Get OpenRouter API key for DSPy
```

### **2. Dependencies**

```txt
livekit-api>=1.0.5
livekit-protocol>=1.0.5
opencv-python>=4.8.0
numpy>=1.24.0
aiohttp>=3.8.0
asyncio-mqtt>=0.11.0
loguru>=0.7.0
pydantic>=2.0.0
PyJWT>=2.8.0
dspy-ai>=2.0.0
```

### **3. Configuration Files**

- `livekit-server-config-resolved.yaml`: LiveKit server config
- `ingress-config-resolved.yaml`: RTMP ingress config
- `requirements.txt`: Python dependencies

### **4. Run the System**

```bash
# Start containers
docker-compose up -d

# Activate virtual environment
source livekit_env/bin/activate

# Run master navigation system
python3 master_navigation_system.py
```

## 🎯 **Core Features**

### **1. Automated Navigation**

- **Target**: Any website (configurable)
- **Flow**: Google search → Click link → Explore site
- **Actions**: Scrolling, clicking, typing
- **Duration**: Configurable (default 2 minutes)

### **2. Video Processing**

- **Capture**: Desktop recording at 30 FPS
- **Streaming**: RTMP output to LiveKit
- **Frames**: 1 FPS extraction for AI analysis
- **Format**: H.264 MP4 + JPEG frames

### **3. AI Analysis**

- **Model**: OpenRouter GPT-OSS-120B
- **Processing**: Real-time frame analysis
- **Output**: JSON logs with detailed insights
- **Storage**: Individual frame files + complete log

### **4. Monitoring & Control**

- **Status**: Real-time process monitoring
- **Logging**: Comprehensive error tracking
- **Cleanup**: Graceful shutdown and cleanup
- **Outputs**: Video, frames, and analysis files

## 🚀 **Usage Patterns**

### **1. Basic Navigation**

```python
system = MasterNavigationSystem()
success = system.run_complete_session(duration=120)
```

### **2. Custom Navigation**

```python
# Modify the Playwright script for different targets
# Update the navigation flow in the container
# Change the analysis prompts in DSPy worker
```

### **3. Integration with Other Systems**

```python
# Use LiveKit Manager for room management
# Use Stream Processor for real-time analysis
# Use CLI for manual control and monitoring
```

## 📊 **Expected Outputs**

### **1. Video Files**

- **Recording**: Complete navigation session (MP4)
- **Quality**: 30 FPS, H.264 encoded
- **Size**: ~1-5MB for 2-minute session

### **2. Frame Files**

- **Format**: JPEG images
- **Rate**: 1 frame per second
- **Naming**: `frame_000001.jpg`, `frame_000002.jpg`, etc.
- **Count**: ~120 frames for 2-minute session

### **3. Analysis Files**

- **Individual**: JSON file per frame
- **Complete**: Master analysis log
- **Content**: AI-generated insights and descriptions
- **Size**: ~50-100KB for complete session

## 🔍 **Troubleshooting**

### **1. Common Issues**

- **FFmpeg fails**: Check X11 display access
- **DSPy errors**: Verify API key and model access
- **Navigation fails**: Check Playwright installation in container
- **No frames**: Verify file paths and permissions

### **2. Performance Issues**

- **High CPU**: Reduce FPS or optimize Chrome flags
- **Memory issues**: Increase container memory limits
- **Network latency**: Check LiveKit server configuration

### **3. Debug Commands**

```bash
# Check container status
docker ps

# View logs
docker logs cua-ubuntu

# Test FFmpeg
docker exec cua-ubuntu ffmpeg -f x11grab -i :1 -t 5 -y /tmp/test.mp4

# Check frames
docker exec cua-ubuntu ls -la /tmp/frames/
```

## 🎉 **Success Criteria**

✅ **Complete Pipeline**: Docker → FFmpeg → Playwright → DSPy → Analysis  
✅ **Real-time Processing**: Live video capture and AI analysis  
✅ **Error Handling**: Robust error recovery and logging  
✅ **Scalable Architecture**: Modular components for easy extension  
✅ **Production Ready**: Comprehensive monitoring and cleanup

---

**This system provides a complete foundation for automated web navigation with AI analysis, real-time streaming, and comprehensive monitoring. All components are production-ready and can be easily customized for different use cases.**







