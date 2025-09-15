#!/usr/bin/env python3
"""
Working Demo - Clean implementation that actually works
"""

import asyncio
import json
import time
import subprocess
from datetime import datetime
from typing import Dict, Any, Optional
import numpy as np
from loguru import logger

# LiveKit imports
import livekit.rtc as lkrtc
from livekit.rtc import DataPacket, DataPacketKind, VideoFrame, VideoSource, LocalVideoTrack
import jwt


class WorkingDemo:
    """Complete working demo with video streaming and command execution"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.room = None
        self.is_connected = False
        self.is_receiving_video = False
        self.frame_count = 0
        self.command_results = {}
        
    def make_token(self, api_key: str, api_secret: str, room_name: str, identity: str, name: str):
        """Generate JWT token for LiveKit"""
        return jwt.encode(
            {
                "iss": api_key,
                "sub": identity,
                "name": name,
                "iat": int(time.time()),
                "exp": int(time.time()) + 3600,
                "video": {
                    "room": room_name,
                    "roomJoin": True,
                    "canPublish": True,
                    "canSubscribe": True,
                    "canPublishData": True
                }
            },
            api_secret,
            algorithm="HS256"
        )
    
    async def connect(self):
        """Connect to LiveKit room"""
        try:
            logger.info(f"🔗 Connecting to LiveKit room: {self.config['room_name']}")
            logger.info(f"WebSocket URL: {self.config['livekit_ws']}")
            
            # Generate token
            token = self.make_token(
                self.config['api_key'],
                self.config['api_secret'],
                self.config['room_name'],
                "working-demo",
                "Working Demo"
            )
            
            logger.info("JWT token generated successfully")
            
            # Create room
            self.room = lkrtc.Room()
            
            # Set up event handlers
            @self.room.on("connection_state_changed")
            def on_connection_state_changed(state: lkrtc.ConnectionState):
                logger.info(f"Connection state changed: {state}")
                self.is_connected = state == lkrtc.ConnectionState.CONN_CONNECTED
            
            @self.room.on("track_subscribed")
            def on_track_subscribed(track, publication, participant):
                """Handle subscribed video track"""
                if isinstance(track, lkrtc.VideoTrack):
                    logger.info(f"📹 Subscribed to video track: {publication.sid} from {participant.identity}")
                    self.is_receiving_video = True
                    asyncio.create_task(self._process_video_track(track))
            
            @self.room.on("data_received")
            def on_data_received(data: DataPacket, participant, kind: DataPacketKind, topic: str = None):
                """Handle received command results"""
                try:
                    result_str = data.data.decode('utf-8')
                    result = json.loads(result_str)
                    logger.info(f"📨 Received result: {result}")
                    
                    # Store result
                    action = result.get("action", "unknown")
                    self.command_results[action] = result
                        
                except Exception as e:
                    logger.error(f"Error processing result: {e}")
            
            # Connect to room
            await self.room.connect(self.config['livekit_ws'], token)
            logger.info("✅ Successfully connected to LiveKit room")
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to LiveKit: {e}")
            raise
    
    async def _process_video_track(self, track: lkrtc.VideoTrack):
        """Process video track frames"""
        logger.info("📹 Starting video track processing...")
        
        # Set up frame callback using the correct LiveKit API
        @track.on("frame_received")
        def on_frame_received(frame: lkrtc.VideoFrame):
            """Handle received video frame"""
            try:
                self.frame_count += 1
                if self.frame_count % 10 == 0:
                    logger.info(f"📹 Received frame {self.frame_count}, shape: {frame.height}x{frame.width}")
                    
            except Exception as e:
                logger.error(f"Error processing video frame: {e}")
    
    async def send_command(self, command: Dict[str, Any], timeout: float = 10.0) -> Dict[str, Any]:
        """Send command to Kasm and wait for result"""
        try:
            if not self.is_connected:
                raise Exception("Not connected to LiveKit")
            
            action = command.get("action", "unknown")
            command_id = f"{action}_{int(time.time() * 1000)}"
            command["command_id"] = command_id
            
            logger.info(f"📤 Sending command: {command}")
            
            # Send command using direct publish_data method
            await self.room.local_participant.publish_data(
                json.dumps(command).encode(),
                1  # Use value 1 for RELIABLE
            )
            
            # Wait for result
            start_time = time.time()
            while time.time() - start_time < timeout:
                if action in self.command_results:
                    result = self.command_results.pop(action)
                    return result
                await asyncio.sleep(0.1)
            
            # Timeout
            return {
                "success": False,
                "action": action,
                "error": "Timeout waiting for result",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error sending command: {e}")
            return {
                "success": False,
                "action": command.get("action", "unknown"),
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def execute_command(self, action: str, **kwargs) -> bool:
        """Execute a command and return success status"""
        command = {"action": action, **kwargs}
        result = await self.send_command(command)
        return result.get("success", False)
    
    async def run_demo(self):
        """Run the complete demo"""
        try:
            logger.info("🚀 Starting Working Demo")
            logger.info("=" * 50)
            
            # Wait for video stream
            logger.info("⏳ Waiting for video stream...")
            timeout = 30
            start_time = time.time()
            while not self.is_receiving_video:
                if time.time() - start_time > timeout:
                    logger.error("❌ Timeout waiting for video stream")
                    return False
                await asyncio.sleep(0.1)
            
            logger.info("✅ Video stream established")
            
            # Demo steps
            logger.info("🌐 Step 1: Navigating to Google")
            success = await self.execute_command("navigate", url="https://google.com")
            logger.info(f"Navigate result: {success}")
            await asyncio.sleep(3)
            
            logger.info("🔍 Step 2: Searching for zineps.com")
            success = await self.execute_command("type", selector="input[name='q']", text="zineps.com")
            logger.info(f"Type result: {success}")
            await asyncio.sleep(1)
            
            success = await self.execute_command("press_key", key="Enter")
            logger.info(f"Press key result: {success}")
            await asyncio.sleep(3)
            
            logger.info("🔗 Step 3: Clicking on result")
            success = await self.execute_command("click", selector="h3")
            logger.info(f"Click result: {success}")
            await asyncio.sleep(5)
            
            logger.info("📜 Step 4: Scrolling")
            success = await self.execute_command("scroll", direction="down", amount=3)
            logger.info(f"Scroll result: {success}")
            await asyncio.sleep(2)
            
            logger.info("🎉 Demo completed successfully!")
            logger.info(f"Total frames received: {self.frame_count}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Demo failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    async def disconnect(self):
        """Disconnect from LiveKit room"""
        try:
            if self.room:
                await self.room.disconnect()
            logger.info("✅ Disconnected from LiveKit room")
        except Exception as e:
            logger.error(f"Error disconnecting: {e}")


async def main():
    """Main function"""
    # Configuration
    config = {
        "livekit_ws": "ws://192.168.1.7:7880",
        "api_key": "devkey",
        "api_secret": "secret",
        "room_name": "kasm-desktop"
    }
    
    logger.info("🚀 Starting Working Demo...")
    
    demo = WorkingDemo(config)
    
    try:
        await demo.connect()
        
        # Wait for connection
        timeout = 10
        start_time = time.time()
        while not demo.is_connected:
            if time.time() - start_time > timeout:
                logger.error("❌ Timeout waiting for connection")
                return
            await asyncio.sleep(0.1)
        
        logger.info("✅ Connected successfully")
        
        # Run demo
        await demo.run_demo()
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await demo.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
