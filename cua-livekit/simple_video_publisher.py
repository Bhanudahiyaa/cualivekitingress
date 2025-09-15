#!/usr/bin/env python3
"""
Simple Video Publisher - Publishes video stream via LiveKit
"""

import asyncio
import time
import subprocess
import threading
import queue
from datetime import datetime
from typing import Optional
import numpy as np
from loguru import logger

# LiveKit imports
import livekit.rtc as lkrtc
from livekit.rtc import VideoFrame, VideoSource, LocalVideoTrack
import jwt


class SimpleVideoPublisher:
    """Simple video publisher that streams desktop video"""
    
    def __init__(self, config: dict):
        self.config = config
        self.room = None
        self.video_source = None
        self.video_track = None
        self.is_connected = False
        self.is_publishing = False
        self.screen_capture = None
        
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
                "video-publisher",
                "Video Publisher"
            )
            
            logger.info("JWT token generated successfully")
            
            # Create room
            self.room = lkrtc.Room()
            
            # Set up event handlers
            @self.room.on("connection_state_changed")
            def on_connection_state_changed(state: lkrtc.ConnectionState):
                logger.info(f"Connection state changed: {state}")
                self.is_connected = state == lkrtc.ConnectionState.CONN_CONNECTED
            
            # Connect to room
            await self.room.connect(self.config['livekit_ws'], token)
            logger.info("✅ Successfully connected to LiveKit room")
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to LiveKit: {e}")
            raise
    
    def start_screen_capture(self):
        """Start FFmpeg screen capture"""
        logger.info("🎬 Starting FFmpeg screen capture...")
        
        cmd = [
            "ffmpeg", "-f", "x11grab", "-i", self.config['display'],
            "-c:v", "rawvideo", "-pix_fmt", "rgb24",
            "-r", str(self.config['fps']), "-s", f"{self.config['width']}x{self.config['height']}",
            "-f", "rawvideo", "-bufsize", "0", "-"
        ]
        
        logger.info(f"FFmpeg command: {' '.join(cmd)}")
        
        self.screen_capture = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        logger.info("✅ FFmpeg screen capture started")
    
    async def start_publishing(self):
        """Start publishing video"""
        try:
            logger.info("📹 Creating video track...")
            self.video_source = VideoSource(self.config['width'], self.config['height'])
            self.video_track = LocalVideoTrack.create_video_track("desktop", self.video_source)
            
            # Publish video track
            await self.room.local_participant.publish_track(self.video_track)
            logger.info("✅ Video track published successfully")
            
            # Start screen capture
            self.start_screen_capture()
            
            # Start video processing loop
            self.is_publishing = True
            await self._video_processing_loop()
            
        except Exception as e:
            logger.error(f"Failed to start publishing: {e}")
            raise
    
    async def _video_processing_loop(self):
        """Main video processing loop"""
        frame_count = 0
        frame_interval = 1.0 / self.config['fps']
        expected_frame_size = self.config['width'] * self.config['height'] * 3  # RGB
        
        logger.info(f"Starting video processing loop at {self.config['fps']} FPS")
        
        while self.is_connected and self.is_publishing:
            try:
                start_time = time.time()
                
                # Read frame from FFmpeg
                if self.screen_capture and self.screen_capture.poll() is None:
                    frame_data = self.screen_capture.stdout.read(expected_frame_size)
                    if len(frame_data) == expected_frame_size:
                        frame_count += 1
                        
                        try:
                            # Convert to numpy array
                            frame = np.frombuffer(frame_data, dtype=np.uint8)
                            frame = frame.reshape((self.config['height'], self.config['width'], 3))
                            
                            # Convert RGB to ABGR format for LiveKit
                            frame_bgr = frame[:, :, ::-1]  # RGB to BGR
                            frame_abgr = np.concatenate([frame_bgr, np.full((frame.shape[0], frame.shape[1], 1), 255, dtype=np.uint8)], axis=2)
                            
                            # Create VideoFrame for LiveKit
                            video_frame = VideoFrame(
                                width=self.config['width'],
                                height=self.config['height'],
                                type=2,  # ABGR format
                                data=frame_abgr.tobytes()
                            )
                            
                            # Publish frame
                            self.video_source.capture_frame(video_frame)
                            
                            if frame_count % 30 == 0:
                                logger.info(f"Published frame {frame_count}")
                                
                        except Exception as e:
                            logger.error(f"Error processing frame {frame_count}: {e}")
                            continue
                
                # Maintain FPS
                elapsed = time.time() - start_time
                sleep_time = max(0, frame_interval - elapsed)
                await asyncio.sleep(sleep_time)
                
            except Exception as e:
                logger.error(f"Error in video processing loop: {e}")
                await asyncio.sleep(1)
    
    async def stop(self):
        """Stop publishing and cleanup"""
        try:
            self.is_publishing = False
            if self.screen_capture:
                self.screen_capture.terminate()
                try:
                    self.screen_capture.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.screen_capture.kill()
            
            if self.room:
                await self.room.disconnect()
            
            logger.info("✅ Publisher stopped successfully")
            
        except Exception as e:
            logger.error(f"Error stopping publisher: {e}")


async def main():
    """Main function"""
    import os
    
    # Configuration
    config = {
        "livekit_ws": os.getenv("LIVEKIT_WS", "ws://livekit:7880"),
        "api_key": os.getenv("LIVEKIT_API_KEY", "devkey"),
        "api_secret": os.getenv("LIVEKIT_API_SECRET", "secret"),
        "room_name": os.getenv("ROOM_NAME", "kasm-desktop"),
        "display": os.getenv("DISPLAY", ":1"),
        "width": int(os.getenv("WIDTH", "1024")),
        "height": int(os.getenv("HEIGHT", "768")),
        "fps": int(os.getenv("FPS", "1"))
    }
    
    logger.info("🚀 Starting Simple Video Publisher...")
    logger.info(f"Room: {config['room_name']}")
    logger.info(f"Display: {config['display']}")
    logger.info(f"Resolution: {config['width']}x{config['height']}")
    logger.info(f"FPS: {config['fps']}")
    
    publisher = SimpleVideoPublisher(config)
    
    try:
        await publisher.connect()
        await publisher.start_publishing()
        
        # Keep running
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("🛑 Shutting down...")
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await publisher.stop()


if __name__ == "__main__":
    asyncio.run(main())
