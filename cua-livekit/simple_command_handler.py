#!/usr/bin/env python3
"""
Simple Command Handler - Receives high-level commands via LiveKit
and executes them using xdotool (the working approach)
"""

import asyncio
import json
import time
import subprocess
from datetime import datetime
from typing import Dict, Any
from loguru import logger

# LiveKit imports
import livekit.rtc as lkrtc
from livekit.rtc import VideoFrame, VideoSource, LocalVideoTrack, DataPacket, DataPacketKind
import jwt


class SimpleCommandHandler:
    """Handles high-level commands and executes them via xdotool"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.room = None
        self.is_connected = False
        self.is_publishing = False
        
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
                "command-handler",
                "Command Handler"
            )
            
            logger.info("JWT token generated successfully")
            
            # Create room
            self.room = lkrtc.Room()
            
            # Set up event handlers
            @self.room.on("connection_state_changed")
            def on_connection_state_changed(state: lkrtc.ConnectionState):
                logger.info(f"Connection state changed: {state}")
                self.is_connected = state == lkrtc.ConnectionState.CONN_CONNECTED
            
            @self.room.on("data_received")
            def on_data_received(data: DataPacket, participant, kind: DataPacketKind, topic: str = None):
                """Handle incoming commands from controller"""
                try:
                    command_str = data.data.decode('utf-8')
                    command = json.loads(command_str)
                    logger.info(f"📨 Received command: {command}")
                    
                    # Process command asynchronously
                    asyncio.create_task(self._process_command(command))
                    
                except Exception as e:
                    logger.error(f"Error processing command: {e}")
            
            # Connect to room
            await self.room.connect(self.config['livekit_ws'], token)
            logger.info("✅ Successfully connected to LiveKit room")
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to LiveKit: {e}")
            raise
    
    async def _process_command(self, command: Dict[str, Any]):
        """Process command from controller"""
        try:
            action = command.get("action")
            result = {"success": False, "action": action, "timestamp": datetime.now().isoformat()}
            
            if action == "navigate":
                url = command.get("url", "")
                success = await self._navigate_to_url(url)
                result["success"] = success
                result["url"] = url
                
            elif action == "click":
                selector = command.get("selector", "")
                success = await self._click_element(selector)
                result["success"] = success
                result["selector"] = selector
                
            elif action == "type":
                selector = command.get("selector", "")
                text = command.get("text", "")
                success = await self._type_text(selector, text)
                result["success"] = success
                result["selector"] = selector
                result["text"] = text
                
            elif action == "press_key":
                key = command.get("key", "")
                success = await self._press_key(key)
                result["success"] = success
                result["key"] = key
                
            elif action == "scroll":
                direction = command.get("direction", "down")
                amount = command.get("amount", 3)
                success = await self._scroll_page(direction, amount)
                result["success"] = success
                result["direction"] = direction
                result["amount"] = amount
                
            else:
                result["error"] = f"Unknown action: {action}"
            
            # Send result back to controller
            await self._send_command_result(result)
            
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            result = {
                "success": False,
                "action": command.get("action", "unknown"),
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
            await self._send_command_result(result)
    
    async def _navigate_to_url(self, url: str) -> bool:
        """Navigate to URL using xdotool"""
        try:
            logger.info(f"🌐 Navigating to: {url}")
            
            # Launch Chrome with URL
            cmd = [
                "docker", "exec", "cua", 
                "bash", "-c", 
                f"export DISPLAY=:1 && google-chrome --no-sandbox --disable-dev-shm-usage --disable-gpu --disable-web-security --user-data-dir=/tmp/chrome-user-data --new-window {url} &"
            ]
            subprocess.run(cmd, check=True, timeout=10)
            await asyncio.sleep(3)  # Wait for page to load
            
            logger.info(f"✅ Successfully navigated to: {url}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to navigate to {url}: {e}")
            return False
    
    async def _click_element(self, selector: str) -> bool:
        """Click element by selector (simplified to click coordinates)"""
        try:
            logger.info(f"🖱️  Clicking: {selector}")
            
            # For demo purposes, click in different areas based on selector
            if "input" in selector:
                x, y = 400, 300  # Search box area
            elif "h3" in selector:
                x, y = 500, 200  # Search result area
            else:
                x, y = 512, 384  # Center of screen
            
            # Click using xdotool
            cmd = ["docker", "exec", "cua", "xdotool", "mousemove", str(x), str(y)]
            subprocess.run(cmd, check=True, timeout=5)
            await asyncio.sleep(0.2)
            
            cmd = ["docker", "exec", "cua", "xdotool", "click", "1"]
            subprocess.run(cmd, check=True, timeout=5)
            await asyncio.sleep(0.5)
            
            logger.info(f"✅ Successfully clicked: {selector}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to click {selector}: {e}")
            return False
    
    async def _type_text(self, selector: str, text: str) -> bool:
        """Type text into element by selector"""
        try:
            logger.info(f"⌨️  Typing '{text}' into: {selector}")
            
            # Click on input area first
            if "input" in selector:
                x, y = 400, 300  # Search box area
                cmd = ["docker", "exec", "cua", "xdotool", "mousemove", str(x), str(y)]
                subprocess.run(cmd, check=True, timeout=5)
                await asyncio.sleep(0.2)
                
                cmd = ["docker", "exec", "cua", "xdotool", "click", "1"]
                subprocess.run(cmd, check=True, timeout=5)
                await asyncio.sleep(0.5)
            
            # Type the text
            cmd = ["docker", "exec", "cua", "xdotool", "type", text]
            subprocess.run(cmd, check=True, timeout=5)
            await asyncio.sleep(0.5)
            
            logger.info(f"✅ Successfully typed into: {selector}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to type into {selector}: {e}")
            return False
    
    async def _press_key(self, key: str) -> bool:
        """Press a key"""
        try:
            logger.info(f"⌨️  Pressing key: {key}")
            
            cmd = ["docker", "exec", "cua", "xdotool", "key", key]
            subprocess.run(cmd, check=True, timeout=5)
            await asyncio.sleep(0.5)
            
            logger.info(f"✅ Successfully pressed key: {key}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to press key {key}: {e}")
            return False
    
    async def _scroll_page(self, direction: str, amount: int) -> bool:
        """Scroll the page"""
        try:
            logger.info(f"📜 Scrolling {direction} {amount} times")
            
            for _ in range(amount):
                if direction == "down":
                    cmd = ["docker", "exec", "cua", "xdotool", "key", "Page_Down"]
                else:
                    cmd = ["docker", "exec", "cua", "xdotool", "key", "Page_Up"]
                subprocess.run(cmd, check=True, timeout=5)
                await asyncio.sleep(0.5)
            
            logger.info(f"✅ Successfully scrolled {direction}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to scroll {direction}: {e}")
            return False
    
    async def _send_command_result(self, result: Dict[str, Any]):
        """Send command result back to controller"""
        try:
            if self.room and self.is_connected:
                data = json.dumps(result).encode('utf-8')
                await self.room.local_participant.publish_data(
                    data,
                    1  # Use value 1 for RELIABLE
                )
                logger.info(f"📤 Sent result: {result['success']}")
        except Exception as e:
            logger.error(f"Error sending result: {e}")
    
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
    import os
    
    # Configuration
    config = {
        "livekit_ws": os.getenv("LIVEKIT_WS", "ws://livekit:7880"),
        "api_key": os.getenv("LIVEKIT_API_KEY", "devkey"),
        "api_secret": os.getenv("LIVEKIT_API_SECRET", "secret"),
        "room_name": os.getenv("ROOM_NAME", "kasm-desktop")
    }
    
    logger.info("🚀 Starting Simple Command Handler...")
    logger.info(f"Room: {config['room_name']}")
    
    handler = SimpleCommandHandler(config)
    
    try:
        await handler.connect()
        
        # Keep running to handle commands
        logger.info("✅ Command handler ready, waiting for commands...")
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("🛑 Shutting down...")
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await handler.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
