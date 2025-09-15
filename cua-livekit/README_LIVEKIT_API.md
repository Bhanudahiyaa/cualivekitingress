# LiveKit API Integration

This directory contains comprehensive LiveKit API and SDK integration for managing LiveKit rooms, participants, streams, and analytics.

## 🚀 Features

### Core Components

1. **LiveKitManager** (`livekit_manager.py`) - High-level API for LiveKit management
2. **StreamProcessor** (`stream_processor.py`) - Advanced video stream processing
3. **LiveKitCLI** (`livekit_cli.py`) - Command-line interface for all operations
4. **Enhanced Stream Checker** (`enhanced_stream_checker.py`) - Comprehensive stream validation

### Key Capabilities

- ✅ **Room Management**: Create, delete, list, and monitor rooms
- ✅ **Participant Management**: List, remove, and manage participants
- ✅ **Ingress Management**: Create and manage RTMP ingress endpoints
- ✅ **Token Generation**: Create JWT tokens for different participant roles
- ✅ **Stream Processing**: Real-time video processing with AI integration
- ✅ **Analytics**: Comprehensive room and stream analytics
- ✅ **Health Monitoring**: System health checks and monitoring
- ✅ **Event Handling**: Customizable event handlers for all operations

## 📦 Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Or install individual packages
pip install livekit-api livekit-protocol opencv-python numpy loguru PyJWT
```

## 🛠️ Quick Start

### 1. Basic Room Management

```python
from livekit_manager import LiveKitManager, LiveKitConfig

# Configuration
config = LiveKitConfig(
    ws_url="ws://127.0.0.1:7880",
    api_key="devkey",
    api_secret="secret"
)

# Create manager
async with LiveKitManager(config) as manager:
    # List rooms
    rooms = await manager.list_rooms()
    print(f"Found {len(rooms)} rooms")

    # Create a room
    room = await manager.create_room("my_room", {"description": "My test room"})
    print(f"Created room: {room.name}")

    # Get analytics
    analytics = await manager.get_room_analytics("my_room")
    print(f"Analytics: {analytics}")
```

### 2. Stream Processing

```python
from stream_processor import StreamProcessor, ProcessingConfig

# Processing configuration
processing_config = ProcessingConfig(
    save_frames=True,
    display_window=True,
    ai_processing=True,
    analytics_enabled=True
)

# Create processor
processor = StreamProcessor(processing_config, config)

# Connect and process
await processor.connect("my_room", "processor")
# Processing happens automatically when video tracks are available
```

### 3. Ingress Management

```python
# Create ingress endpoint
ingress = await manager.create_ingress(
    room_name="my_room",
    participant_identity="streamer",
    participant_name="Live Streamer"
)

print(f"RTMP URL: {ingress['url']}")
print(f"Stream Key: {ingress['stream_key']}")
```

## 🖥️ Command Line Interface

The CLI provides easy access to all LiveKit functionality:

```bash
# List rooms
python livekit_cli.py rooms

# Create a room
python livekit_cli.py create-room "my_room" --metadata '{"description": "Test room"}'

# List participants
python livekit_cli.py participants "my_room"

# Create ingress
python livekit_cli.py ingress create "my_room" --identity "streamer"

# Get analytics
python livekit_cli.py analytics "my_room"

# Health check
python livekit_cli.py health

# Process video stream
python livekit_cli.py stream "my_room" --ai-processing --save-frames
```

## 📊 Analytics and Monitoring

### Room Analytics

```python
analytics = await manager.get_room_analytics("my_room")
print(f"Participants: {analytics['total_participants']}")
print(f"Publishers: {analytics['publishers']}")
print(f"Total tracks: {analytics['total_tracks']}")
```

### Stream Processing Analytics

```python
# Get processing statistics
stats = processor.get_analytics()
print(f"Frames processed: {stats['total_frames']}")
print(f"Average FPS: {stats['avg_fps']}")
print(f"Processing time: {stats['avg_processing_time_ms']}ms")
```

### Health Monitoring

```python
health = await manager.health_check()
print(f"Status: {health['status']}")
print(f"API Response Time: {health['api_response_time_ms']}ms")
print(f"Active Rooms: {health['active_rooms']}")
```

## 🎬 Stream Processing Features

### AI Integration

The stream processor supports AI-powered frame analysis:

```python
class CustomAIProcessor:
    def process_frame(self, frame):
        # Your AI processing logic here
        annotations = self.detect_objects(frame)
        processed_frame = self.draw_annotations(frame, annotations)
        return processed_frame, annotations
```

### Frame Saving

```python
processing_config = ProcessingConfig(
    save_frames=True,
    frame_save_interval=30,  # Save every 30 frames
    display_window=True
)
```

### Event Handling

```python
def on_frame_processed(frame_info):
    print(f"Processed frame {frame_info.frame_number}")

def on_track_subscribed(track, publication, participant):
    print(f"New video track: {publication.sid}")

processor.on_event("frame_processed", on_frame_processed)
processor.on_event("track_subscribed", on_track_subscribed)
```

## 🔧 Configuration

### LiveKit Configuration

```python
config = LiveKitConfig(
    ws_url="ws://127.0.0.1:7880",  # LiveKit server URL
    api_key="devkey",              # API key
    api_secret="secret",           # API secret
    redis_url="redis://localhost:6379"  # Optional Redis URL
)
```

### Processing Configuration

```python
processing_config = ProcessingConfig(
    save_frames=False,             # Save frames to disk
    frame_save_interval=30,        # Save every N frames
    display_window=True,           # Show video window
    window_name="LiveKit Stream",  # Window title
    ai_processing=False,           # Enable AI processing
    analytics_enabled=True,        # Enable analytics
    max_fps=30                     # Maximum FPS
)
```

## 📝 Examples

### Complete Example: Room with Ingress and Processing

```python
import asyncio
from livekit_manager import LiveKitManager, LiveKitConfig
from stream_processor import StreamProcessor, ProcessingConfig

async def complete_example():
    # Configuration
    config = LiveKitConfig(
        ws_url="ws://127.0.0.1:7880",
        api_key="devkey",
        api_secret="secret"
    )

    # Create room and ingress
    async with LiveKitManager(config) as manager:
        # Create room
        room = await manager.create_room("demo_room")

        # Create ingress
        ingress = await manager.create_ingress(
            room_name="demo_room",
            participant_identity="streamer",
            participant_name="Demo Streamer"
        )

        print(f"Stream to: {ingress['url']}")
        print(f"Stream key: {ingress['stream_key']}")

        # Process stream
        processing_config = ProcessingConfig(
            display_window=True,
            ai_processing=True,
            save_frames=True
        )

        processor = StreamProcessor(processing_config, config)
        await processor.connect("demo_room", "processor")

        # Process for 30 seconds
        await asyncio.sleep(30)

        # Get analytics
        analytics = processor.get_analytics()
        print(f"Processed {analytics['total_frames']} frames")

        await processor.disconnect()

# Run example
asyncio.run(complete_example())
```

## 🚨 Error Handling

All components include comprehensive error handling:

```python
try:
    async with LiveKitManager(config) as manager:
        rooms = await manager.list_rooms()
except Exception as e:
    logger.error(f"Failed to list rooms: {e}")
    # Handle error appropriately
```

## 📚 API Reference

### LiveKitManager

- `list_rooms()` - List all active rooms
- `create_room(name, metadata)` - Create a new room
- `delete_room(name)` - Delete a room
- `get_room(name)` - Get room information
- `list_participants(room_name)` - List room participants
- `create_ingress(room_name, identity, name)` - Create ingress endpoint
- `create_token(room_name, identity, name, ...)` - Create JWT token
- `get_room_analytics(room_name)` - Get room analytics
- `health_check()` - Perform health check

### StreamProcessor

- `connect(room_name, identity)` - Connect to room
- `disconnect()` - Disconnect from room
- `get_analytics()` - Get processing analytics
- `on_event(event_type, handler)` - Register event handler

## 🔍 Troubleshooting

### Common Issues

1. **Connection Failed**: Check LiveKit server URL and credentials
2. **No Video Tracks**: Ensure video is being published to the room
3. **FFmpeg Errors**: Verify FFmpeg is installed and RTMP endpoint is accessible
4. **Token Errors**: Check API key and secret configuration

### Debug Mode

Enable verbose logging:

```python
from loguru import logger
logger.remove()
logger.add(sys.stderr, level="DEBUG")
```

### Health Checks

```bash
# Check system health
python livekit_cli.py health

# Check stream status
python enhanced_stream_checker.py
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.








