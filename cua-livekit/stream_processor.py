#!/usr/bin/env python3
"""
Stream Processor - Advanced video stream processing with LiveKit integration
Handles real-time video processing, AI integration, and stream analytics
"""

import asyncio
import json
import time
import cv2
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
import logging

from livekit import rtc as lkrtc
from loguru import logger

from livekit_manager import LiveKitManager, LiveKitConfig, RoomInfo, ParticipantInfo


@dataclass
class ProcessingConfig:
    """Configuration for stream processing"""
    save_frames: bool = False
    frame_save_interval: int = 30  # Save every N frames
    display_window: bool = True
    window_name: str = "LiveKit Stream"
    ai_processing: bool = False
    analytics_enabled: bool = True
    max_fps: int = 30


@dataclass
class FrameInfo:
    """Information about a processed frame"""
    timestamp: datetime
    frame_number: int
    width: int
    height: int
    channels: int
    processing_time_ms: float
    ai_annotations: Optional[Dict[str, Any]] = None


class AIProcessor:
    """AI processing pipeline for video frames"""
    
    def __init__(self, enabled: bool = False):
        self.enabled = enabled
        self.frame_count = 0
        self.annotations = {}
        
    def process_frame(self, frame: np.ndarray) -> tuple[np.ndarray, Dict[str, Any]]:
        """
        Process a video frame with AI
        
        Args:
            frame: Input frame as numpy array (BGR format)
            
        Returns:
            tuple: (processed_frame, annotations)
        """
        if not self.enabled:
            return frame, {}
        
        start_time = time.time()
        self.frame_count += 1
        
        # Placeholder AI processing - replace with your actual AI pipeline
        annotations = self._mock_ai_processing(frame)
        
        # Apply annotations to frame
        processed_frame = self._apply_annotations(frame, annotations)
        
        processing_time = (time.time() - start_time) * 1000
        
        return processed_frame, {
            "processing_time_ms": processing_time,
            "frame_number": self.frame_count,
            "annotations": annotations
        }
    
    def _mock_ai_processing(self, frame: np.ndarray) -> Dict[str, Any]:
        """Mock AI processing - replace with actual AI pipeline"""
        height, width = frame.shape[:2]
        
        # Simulate object detection
        annotations = {
            "objects": [
                {
                    "class": "person",
                    "confidence": 0.85,
                    "bbox": [width//4, height//4, width//2, height//2]
                }
            ],
            "scene": "indoor",
            "activity": "working",
            "timestamp": datetime.now().isoformat()
        }
        
        return annotations
    
    def _apply_annotations(self, frame: np.ndarray, annotations: Dict[str, Any]) -> np.ndarray:
        """Apply AI annotations to the frame"""
        processed_frame = frame.copy()
        
        # Draw bounding boxes
        for obj in annotations.get("objects", []):
            bbox = obj["bbox"]
            confidence = obj["confidence"]
            class_name = obj["class"]
            
            x1, y1, x2, y2 = bbox
            cv2.rectangle(processed_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Add label
            label = f"{class_name}: {confidence:.2f}"
            cv2.putText(processed_frame, label, (x1, y1-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        # Add timestamp
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        cv2.putText(processed_frame, timestamp, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return processed_frame


class StreamProcessor:
    """Advanced stream processor with LiveKit integration"""
    
    def __init__(self, config: ProcessingConfig, livekit_config: LiveKitConfig):
        self.config = config
        self.livekit_config = livekit_config
        self.livekit_manager = LiveKitManager(livekit_config)
        self.ai_processor = AIProcessor(config.ai_processing)
        
        self.room: Optional[lkrtc.Room] = None
        self.is_connected = False
        self.is_processing = False
        self.frame_count = 0
        self.start_time = None
        self.fps_counter = 0
        self.last_fps_time = time.time()
        
        # Analytics
        self.analytics = {
            "total_frames": 0,
            "processing_times": [],
            "fps_history": [],
            "ai_annotations": [],
            "errors": []
        }
        
        # Event handlers
        self._event_handlers: Dict[str, List[Callable]] = {}
    
    async def connect(self, room_name: str, identity: str = "stream_processor"):
        """Connect to LiveKit room"""
        try:
            logger.info(f"🔗 Connecting to room: {room_name}")
            
            # Create token
            token = self.livekit_manager.create_token(
                room_name=room_name,
                identity=identity,
                name="Stream Processor",
                can_publish=True,
                can_subscribe=True,
                can_publish_data=True
            )
            
            # Create room
            self.room = lkrtc.Room()
            
            # Set up event handlers
            self._setup_room_handlers()
            
            # Connect
            await self.room.connect(self.livekit_config.ws_url, token)
            
            self.is_connected = True
            self.start_time = time.time()
            logger.info("✅ Connected to LiveKit room")
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to room: {e}")
            raise
    
    def _setup_room_handlers(self):
        """Set up LiveKit room event handlers"""
        
        @self.room.on("connected")
        def on_connected():
            logger.info("✅ Connected to LiveKit room")
            self.is_connected = True
            self._emit_event("connected")
        
        @self.room.on("disconnected")
        def on_disconnected():
            logger.info("❌ Disconnected from LiveKit room")
            self.is_connected = False
            self.is_processing = False
            self._emit_event("disconnected")
        
        @self.room.on("track_subscribed")
        def on_track_subscribed(track, publication, participant):
            """Handle subscribed video track"""
            if isinstance(track, lkrtc.VideoTrack):
                logger.info(f"📹 Subscribed to video track: {publication.sid} from {participant.identity}")
                self._emit_event("track_subscribed", track, publication, participant)
                
                # Start processing
                asyncio.create_task(self._process_video_track(track))
        
        @self.room.on("track_unsubscribed")
        def on_track_unsubscribed(track, publication, participant):
            """Handle unsubscribed video track"""
            logger.info(f"📹 Unsubscribed from video track: {publication.sid}")
            self._emit_event("track_unsubscribed", track, publication, participant)
        
        @self.room.on("participant_connected")
        def on_participant_connected(participant):
            """Handle new participant"""
            logger.info(f"👤 Participant connected: {participant.identity}")
            self._emit_event("participant_connected", participant)
        
        @self.room.on("participant_disconnected")
        def on_participant_disconnected(participant):
            """Handle participant disconnect"""
            logger.info(f"👤 Participant disconnected: {participant.identity}")
            self._emit_event("participant_disconnected", participant)
    
    async def _process_video_track(self, track: lkrtc.VideoTrack):
        """Process video track frames"""
        logger.info("🎬 Starting video track processing...")
        self.is_processing = True
        
        try:
            # Create video stream
            video_stream = lkrtc.VideoStream(track)
            
            async for frame_event in video_stream:
                if not self.is_processing:
                    break
                
                await self._process_frame(frame_event.frame)
                
        except Exception as e:
            logger.error(f"❌ Error processing video track: {e}")
            self.analytics["errors"].append({
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "type": "video_processing"
            })
        finally:
            self.is_processing = False
            logger.info("🛑 Stopped video track processing")
    
    async def _process_frame(self, frame: lkrtc.VideoFrame):
        """Process a single video frame"""
        start_time = time.time()
        self.frame_count += 1
        
        try:
            # Convert frame to numpy array
            frame_array = self._convert_frame_to_array(frame)
            if frame_array is None:
                return
            
            # AI processing
            processed_frame, ai_annotations = self.ai_processor.process_frame(frame_array)
            
            # Create frame info
            frame_info = FrameInfo(
                timestamp=datetime.now(),
                frame_number=self.frame_count,
                width=frame_array.shape[1],
                height=frame_array.shape[0],
                channels=frame_array.shape[2],
                processing_time_ms=(time.time() - start_time) * 1000,
                ai_annotations=ai_annotations
            )
            
            # Update analytics
            self._update_analytics(frame_info)
            
            # Save frame if configured
            if self.config.save_frames and self.frame_count % self.config.frame_save_interval == 0:
                await self._save_frame(processed_frame, frame_info)
            
            # Display frame if configured
            if self.config.display_window:
                self._display_frame(processed_frame, frame_info)
            
            # Emit frame processed event
            self._emit_event("frame_processed", frame_info)
            
        except Exception as e:
            logger.error(f"❌ Error processing frame: {e}")
            self.analytics["errors"].append({
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "type": "frame_processing"
            })
    
    def _convert_frame_to_array(self, frame: lkrtc.VideoFrame) -> Optional[np.ndarray]:
        """Convert LiveKit VideoFrame to numpy array"""
        try:
            # Try the standard method first
            return frame.to_ndarray()
        except AttributeError:
            try:
                # Fallback method
                data = np.frombuffer(frame.data, dtype=np.uint8)
                height, width = frame.height, frame.width
                
                # Reshape based on frame format
                if len(data) == width * height * 3:  # RGB
                    return data.reshape((height, width, 3))
                elif len(data) == width * height * 4:  # RGBA
                    return data.reshape((height, width, 4))[:, :, :3]
                else:
                    logger.warning(f"Unexpected frame data size: {len(data)}")
                    return None
            except Exception as e:
                logger.error(f"Failed to convert frame: {e}")
                return None
    
    def _update_analytics(self, frame_info: FrameInfo):
        """Update processing analytics"""
        self.analytics["total_frames"] += 1
        self.analytics["processing_times"].append(frame_info.processing_time_ms)
        
        # Keep only last 1000 entries
        if len(self.analytics["processing_times"]) > 1000:
            self.analytics["processing_times"] = self.analytics["processing_times"][-1000:]
        
        # Calculate FPS
        current_time = time.time()
        self.fps_counter += 1
        
        if current_time - self.last_fps_time >= 1.0:  # Update every second
            fps = self.fps_counter / (current_time - self.last_fps_time)
            self.analytics["fps_history"].append(fps)
            
            # Keep only last 60 FPS measurements
            if len(self.analytics["fps_history"]) > 60:
                self.analytics["fps_history"] = self.analytics["fps_history"][-60:]
            
            self.fps_counter = 0
            self.last_fps_time = current_time
        
        # Store AI annotations
        if frame_info.ai_annotations:
            self.analytics["ai_annotations"].append({
                "timestamp": frame_info.timestamp.isoformat(),
                "frame_number": frame_info.frame_number,
                "annotations": frame_info.ai_annotations
            })
    
    async def _save_frame(self, frame: np.ndarray, frame_info: FrameInfo):
        """Save frame to disk"""
        try:
            import os
            os.makedirs("frames", exist_ok=True)
            
            filename = f"frames/frame_{frame_info.frame_number:06d}_{frame_info.timestamp.strftime('%H%M%S_%f')[:-3]}.jpg"
            cv2.imwrite(filename, frame)
            
            logger.debug(f"💾 Saved frame: {filename}")
            
        except Exception as e:
            logger.error(f"❌ Failed to save frame: {e}")
    
    def _display_frame(self, frame: np.ndarray, frame_info: FrameInfo):
        """Display frame in window"""
        try:
            # Add FPS overlay
            fps = self.analytics["fps_history"][-1] if self.analytics["fps_history"] else 0
            fps_text = f"FPS: {fps:.1f}"
            cv2.putText(frame, fps_text, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Add frame counter
            frame_text = f"Frame: {frame_info.frame_number}"
            cv2.putText(frame, frame_text, (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow(self.config.window_name, frame)
            
            # Check for quit key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                logger.info("🛑 Quit requested")
                self.stop_processing()
                
        except Exception as e:
            logger.error(f"❌ Failed to display frame: {e}")
    
    def stop_processing(self):
        """Stop video processing"""
        self.is_processing = False
        cv2.destroyAllWindows()
        logger.info("🛑 Processing stopped")
    
    async def disconnect(self):
        """Disconnect from LiveKit room"""
        try:
            if self.room:
                await self.room.disconnect()
            self.is_connected = False
            self.is_processing = False
            cv2.destroyAllWindows()
            logger.info("✅ Disconnected from LiveKit room")
        except Exception as e:
            logger.error(f"❌ Error disconnecting: {e}")
    
    def get_analytics(self) -> Dict[str, Any]:
        """Get current processing analytics"""
        avg_processing_time = np.mean(self.analytics["processing_times"]) if self.analytics["processing_times"] else 0
        avg_fps = np.mean(self.analytics["fps_history"]) if self.analytics["fps_history"] else 0
        
        return {
            "total_frames": self.analytics["total_frames"],
            "avg_processing_time_ms": round(avg_processing_time, 2),
            "avg_fps": round(avg_fps, 2),
            "current_fps": self.analytics["fps_history"][-1] if self.analytics["fps_history"] else 0,
            "processing_time": time.time() - self.start_time if self.start_time else 0,
            "errors": len(self.analytics["errors"]),
            "ai_annotations_count": len(self.analytics["ai_annotations"])
        }
    
    def on_event(self, event_type: str, handler: Callable):
        """Register an event handler"""
        if event_type not in self._event_handlers:
            self._event_handlers[event_type] = []
        self._event_handlers[event_type].append(handler)
    
    def _emit_event(self, event_type: str, *args, **kwargs):
        """Emit an event to registered handlers"""
        if event_type in self._event_handlers:
            for handler in self._event_handlers[event_type]:
                try:
                    handler(*args, **kwargs)
                except Exception as e:
                    logger.error(f"❌ Error in event handler for {event_type}: {e}")


# Example usage
async def main():
    """Example usage of StreamProcessor"""
    # Configuration
    livekit_config = LiveKitConfig(
        ws_url="ws://127.0.0.1:7880",
        api_key="devkey",
        api_secret="secret"
    )
    
    processing_config = ProcessingConfig(
        save_frames=True,
        frame_save_interval=30,
        display_window=True,
        ai_processing=True,
        analytics_enabled=True
    )
    
    # Create processor
    processor = StreamProcessor(processing_config, livekit_config)
    
    # Set up event handlers
    def on_frame_processed(frame_info: FrameInfo):
        if frame_info.frame_number % 30 == 0:
            logger.info(f"📊 Processed frame {frame_info.frame_number}, "
                       f"processing time: {frame_info.processing_time_ms:.2f}ms")
    
    processor.on_event("frame_processed", on_frame_processed)
    
    try:
        # Connect to room
        await processor.connect("test_room", "stream_processor")
        
        # Wait for processing
        logger.info("🎬 Processing video stream... Press 'q' to quit")
        
        while processor.is_connected and processor.is_processing:
            await asyncio.sleep(1)
            
            # Print analytics every 10 seconds
            if processor.frame_count % 300 == 0:  # Assuming 30 FPS
                analytics = processor.get_analytics()
                logger.info(f"📊 Analytics: {analytics}")
    
    except KeyboardInterrupt:
        logger.info("🛑 Interrupted by user")
    finally:
        await processor.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
