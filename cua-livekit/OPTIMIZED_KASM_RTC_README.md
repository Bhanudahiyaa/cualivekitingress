# Optimized Kasm RTC Navigation System

A complete solution for replacing VNC-based navigation in KasmWeb with RTC-based navigation using LiveKit, optimized for Docker performance and DSPy integration.

## 🎯 Overview

This system provides:

- **Optimized Docker/Kasm setup** with resource allocation and Chrome performance flags
- **RTC-based navigation** using LiveKit for video streaming and input events
- **Clean DSPy integration interface** with the exact methods requested
- **Human-like input throttling** to prevent browser freezing
- **Comprehensive testing** and setup automation

## 🚀 Quick Start

### 1. Run the Complete Setup

```bash
./setup_optimized_kasm.sh
```

This single command will:

- Clean up existing containers
- Start Redis and LiveKit server
- Launch optimized CUA container with Chrome flags
- Install all dependencies
- Start RTC publisher
- Test the complete system

### 2. Test the System

```bash
python3 test_rtc_system.py
```

### 3. Use in Your Code

```python
from dspy_kasm_interface import DSPyKasmInterface

# Create interface
kasm = DSPyKasmInterface()

# Connect to Kasm RTC
await kasm.connect_to_kasm_rtc()

# Stream frames for processing
def process_frame(frame):
    # Your DSPy processing here
    pass

await kasm.stream_frames(process_frame)

# Send input events
await kasm.click(100, 100)
await kasm.type_text("Hello World")
await kasm.navigate_to_url("https://zineps.com")
```

## 📁 File Structure

```
cua-livekit/
├── setup_optimized_kasm.sh          # Complete setup script
├── test_rtc_system.py               # Comprehensive test suite
├── dspy_kasm_interface.py           # Clean DSPy integration interface
├── kasm_rtc_controller.py           # RTC controller (fixed)
├── kasm_rtc_publisher_fixed.py      # RTC publisher (optimized)
├── scripts/
│   ├── up_cua.sh                    # Optimized Docker run command
│   └── optimize_chrome.sh           # Chrome optimization script
└── recordings/                      # MP4 recordings directory
```

## 🔧 Docker Optimizations

### Resource Allocation

- **Shared Memory**: 2GB (`--shm-size=2g`)
- **CPU**: 4 cores (`--cpus="4"`)
- **Memory**: 6GB (`-m 6g`)

### Chrome Performance Flags

- Disabled unnecessary features (extensions, plugins, images, JS)
- Single process mode for stability
- Memory pressure optimizations
- Background throttling disabled
- GPU acceleration disabled for container compatibility

## 🎮 DSPy Integration Interface

### Core Methods (as requested)

```python
# 1. Connect to Kasm RTC
await kasm.connect_to_kasm_rtc() -> bool

# 2. Stream frames for processing
await kasm.stream_frames(callback: Callable[[np.ndarray], None]) -> bool

# 3. Send input events
await kasm.send_input(event: InputEvent) -> bool
```

### Convenience Methods

```python
# Mouse actions
await kasm.click(x: int, y: int, button: int = 1) -> bool
await kasm.move_mouse(x: int, y: int) -> bool
await kasm.scroll(direction: str, amount: int = 1) -> bool

# Keyboard actions
await kasm.press_key(key: str, modifiers: list = None) -> bool
await kasm.type_text(text: str) -> bool

# High-level navigation
await kasm.navigate_to_url(url: str) -> bool
await kasm.search_google(query: str) -> bool
await kasm.click_element(x: int, y: int, description: str = "") -> bool
await kasm.scroll_page(direction: str = "down", amount: int = 3) -> bool

# Utility methods
kasm.get_current_frame() -> Optional[np.ndarray]
kasm.get_frame_count() -> int
kasm.is_ready() -> bool
```

## 🎬 Video Streaming

### FFmpeg Configuration

- **Format**: x11grab (X11 desktop capture)
- **Resolution**: 1280x720 (configurable)
- **FPS**: 1 (configurable, optimized for automation)
- **Codec**: H.264 with optimized settings
- **Output**: Raw RGB frames for LiveKit

### LiveKit Integration

- **Video Source**: Custom VideoSource for frame publishing
- **Data Channel**: Reliable data channel for input events
- **Token Authentication**: JWT-based security
- **Error Handling**: Comprehensive retry and fallback logic

## 🖱️ Input Event System

### Event Types

```python
class InputEventType(Enum):
    MOUSE_CLICK = "mouse_click"
    MOUSE_MOVE = "mouse_move"
    KEY_PRESS = "key_press"
    SCROLL = "scroll"
```

### Throttling

- **Minimum delay**: 100ms between actions
- **Human-like delays**: Random delays between min/max
- **Event queuing**: Prevents flooding the browser
- **Error handling**: Graceful failure recovery

### Implementation

- **xdotool**: Direct X11 input simulation
- **Asynchronous**: Non-blocking event processing
- **Reliable**: Error handling and retry logic

## 🧪 Testing

### Test Suite (`test_rtc_system.py`)

1. **Connection Test**: Verify RTC connection
2. **Frame Streaming Test**: Check video frame reception
3. **Input Events Test**: Test all input types
4. **Navigation Test**: High-level navigation
5. **Performance Test**: FPS and response time

### Manual Testing

```bash
# Test RTC connection
python3 -c "
from dspy_kasm_interface import DSPyKasmInterface
import asyncio

async def test():
    kasm = DSPyKasmInterface()
    await kasm.connect_to_kasm_rtc()
    await kasm.stream_frames(lambda f: print(f'Frame: {f.shape}'))
    await asyncio.sleep(5)
    await kasm.disconnect()

asyncio.run(test())
"
```

## 🔍 Troubleshooting

### Common Issues

1. **Container not starting**

   ```bash
   # Check Docker resources
   docker system df
   docker system prune
   ```

2. **RTC connection failed**

   ```bash
   # Check LiveKit server
   docker logs livekit
   # Check network connectivity
   docker exec cua ping host.docker.internal
   ```

3. **Video not streaming**

   ```bash
   # Check publisher logs
   docker exec cua ps aux | grep python
   # Check display
   docker exec cua xdpyinfo -display :1
   ```

4. **Input events not working**
   ```bash
   # Check xdotool
   docker exec cua xdotool --version
   # Test manual input
   docker exec cua xdotool mousemove 100 100 click 1
   ```

### Performance Issues

1. **High CPU usage**

   - Reduce FPS in configuration
   - Check Chrome flags are applied
   - Monitor container resources

2. **Memory issues**

   - Increase container memory limit
   - Check for memory leaks in frame processing
   - Reduce frame queue size

3. **Network latency**
   - Check LiveKit server configuration
   - Verify network connectivity
   - Monitor bandwidth usage

## 📊 Performance Metrics

### Expected Performance

- **FPS**: 1-10 (configurable)
- **Latency**: <500ms for input events
- **Memory**: <2GB container usage
- **CPU**: <50% on 4-core system

### Monitoring

```python
# Get performance metrics
fps = kasm.get_frame_count() / duration
is_ready = kasm.is_ready()
current_frame = kasm.get_current_frame()
```

## 🔐 Security

### Authentication

- JWT tokens with expiration
- API key/secret authentication
- Room-based access control

### Network

- WebSocket connections
- Encrypted data transmission
- Local network only (configurable)

## 🚀 Production Deployment

### Environment Variables

```bash
export LIVEKIT_WS="ws://your-server:7880"
export LIVEKIT_API_KEY="your-api-key"
export LIVEKIT_API_SECRET="your-secret"
export KASM_ROOM_NAME="your-room"
```

### Scaling

- Multiple rooms for different sessions
- Load balancing for multiple containers
- Redis clustering for high availability

## 📝 API Reference

### DSPyKasmInterface

#### Methods

- `connect_to_kasm_rtc() -> bool`
- `stream_frames(callback) -> bool`
- `send_input(event) -> bool`
- `click(x, y, button=1) -> bool`
- `move_mouse(x, y) -> bool`
- `press_key(key, modifiers=None) -> bool`
- `type_text(text) -> bool`
- `scroll(direction, amount=1) -> bool`
- `navigate_to_url(url) -> bool`
- `search_google(query) -> bool`
- `disconnect()`

#### Properties

- `is_connected: bool`
- `is_streaming: bool`
- `frame_count: int`
- `current_frame: Optional[np.ndarray]`

## 🎉 Success Criteria

✅ **Docker Performance**: Optimized resource allocation and Chrome flags  
✅ **RTC Navigation**: LiveKit-based video streaming and input events  
✅ **DSPy Interface**: Clean abstraction with requested methods  
✅ **Human-like Input**: Throttled, realistic interaction patterns  
✅ **Error Handling**: Comprehensive retry and fallback logic  
✅ **Testing**: Complete test suite and validation  
✅ **Documentation**: Comprehensive setup and usage guides

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Ready to replace VNC with RTC!** 🚀

The system is now optimized for performance, provides clean DSPy integration, and includes comprehensive testing. Run `./setup_optimized_kasm.sh` to get started!


