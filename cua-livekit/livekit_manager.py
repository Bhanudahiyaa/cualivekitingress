#!/usr/bin/env python3
"""
LiveKit Manager - Comprehensive LiveKit API and SDK Integration
Provides high-level interface for managing LiveKit rooms, participants, and streams
"""

import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
import logging

from livekit import api as lkapi
from livekit import rtc as lkrtc
from loguru import logger


@dataclass
class LiveKitConfig:
    """LiveKit configuration"""
    ws_url: str
    api_key: str
    api_secret: str
    redis_url: Optional[str] = None


@dataclass
class RoomInfo:
    """Room information"""
    sid: str
    name: str
    num_participants: int
    num_publishers: int
    creation_time: datetime
    metadata: Dict[str, Any]


@dataclass
class ParticipantInfo:
    """Participant information"""
    sid: str
    identity: str
    name: str
    metadata: Dict[str, Any]
    joined_at: datetime
    is_publisher: bool
    tracks: List[str]


class LiveKitManager:
    """Comprehensive LiveKit management class"""
    
    def __init__(self, config: LiveKitConfig):
        self.config = config
        self.api = None
        self.rooms: Dict[str, RoomInfo] = {}
        self.participants: Dict[str, List[ParticipantInfo]] = {}
        self._event_handlers: Dict[str, List[Callable]] = {}
        
    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.disconnect()
    
    async def connect(self):
        """Connect to LiveKit API"""
        try:
            self.api = lkapi.LiveKitAPI(
                url=self.config.ws_url,
                api_key=self.config.api_key,
                api_secret=self.config.api_secret
            )
            logger.info(f"✅ Connected to LiveKit API at {self.config.ws_url}")
        except Exception as e:
            logger.error(f"❌ Failed to connect to LiveKit API: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from LiveKit API"""
        if self.api:
            await self.api.aclose()
            logger.info("✅ Disconnected from LiveKit API")
    
    # Room Management
    async def list_rooms(self) -> List[RoomInfo]:
        """List all active rooms"""
        try:
            response = await self.api.room.list_rooms(lkapi.ListRoomsRequest())
            rooms = []
            
            for room in response.rooms:
                room_info = RoomInfo(
                    sid=room.sid,
                    name=room.name,
                    num_participants=room.num_participants,
                    num_publishers=room.num_publishers,
                    creation_time=datetime.fromtimestamp(room.creation_time),
                    metadata=json.loads(room.metadata) if room.metadata else {}
                )
                rooms.append(room_info)
                self.rooms[room.sid] = room_info
            
            logger.info(f"📋 Found {len(rooms)} active rooms")
            return rooms
            
        except Exception as e:
            logger.error(f"❌ Failed to list rooms: {e}")
            return []
    
    async def get_room(self, room_name: str) -> Optional[RoomInfo]:
        """Get specific room by name"""
        rooms = await self.list_rooms()
        for room in rooms:
            if room.name == room_name:
                return room
        return None
    
    async def create_room(self, room_name: str, metadata: Optional[Dict[str, Any]] = None) -> Optional[RoomInfo]:
        """Create a new room"""
        try:
            request = lkapi.CreateRoomRequest(
                name=room_name,
                metadata=json.dumps(metadata or {}),
                empty_timeout=300,  # 5 minutes
                max_participants=100
            )
            
            response = await self.api.room.create_room(request)
            
            room_info = RoomInfo(
                sid=response.room.sid,
                name=response.room.name,
                num_participants=0,
                num_publishers=0,
                creation_time=datetime.fromtimestamp(response.room.creation_time),
                metadata=json.loads(response.room.metadata) if response.room.metadata else {}
            )
            
            self.rooms[response.room.sid] = room_info
            logger.info(f"✅ Created room: {room_name} (SID: {response.room.sid})")
            return room_info
            
        except Exception as e:
            logger.error(f"❌ Failed to create room {room_name}: {e}")
            return None
    
    async def delete_room(self, room_name: str) -> bool:
        """Delete a room"""
        try:
            room = await self.get_room(room_name)
            if not room:
                logger.warning(f"⚠️ Room {room_name} not found")
                return False
            
            request = lkapi.DeleteRoomRequest(room=room_name)
            await self.api.room.delete_room(request)
            
            if room.sid in self.rooms:
                del self.rooms[room.sid]
            
            logger.info(f"✅ Deleted room: {room_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to delete room {room_name}: {e}")
            return False
    
    # Participant Management
    async def list_participants(self, room_name: str) -> List[ParticipantInfo]:
        """List participants in a room"""
        try:
            request = lkapi.ListParticipantsRequest(room=room_name)
            response = await self.api.room.list_participants(request)
            
            participants = []
            for participant in response.participants:
                participant_info = ParticipantInfo(
                    sid=participant.sid,
                    identity=participant.identity,
                    name=participant.name,
                    metadata=json.loads(participant.metadata) if participant.metadata else {},
                    joined_at=datetime.fromtimestamp(participant.joined_at),
                    is_publisher=participant.is_publisher,
                    tracks=[track.sid for track in participant.tracks]
                )
                participants.append(participant_info)
            
            self.participants[room_name] = participants
            logger.info(f"👥 Found {len(participants)} participants in room {room_name}")
            return participants
            
        except Exception as e:
            logger.error(f"❌ Failed to list participants in {room_name}: {e}")
            return []
    
    async def remove_participant(self, room_name: str, identity: str) -> bool:
        """Remove a participant from a room"""
        try:
            request = lkapi.RoomParticipantIdentity(room=room_name, identity=identity)
            await self.api.room.remove_participant(request)
            
            logger.info(f"✅ Removed participant {identity} from room {room_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to remove participant {identity}: {e}")
            return False
    
    async def mute_participant(self, room_name: str, identity: str, track_sid: str, muted: bool) -> bool:
        """Mute/unmute a participant's track"""
        try:
            request = lkapi.MuteRoomTrackRequest(
                room=room_name,
                identity=identity,
                track_sid=track_sid,
                muted=muted
            )
            await self.api.room.mute_published_track(request)
            
            action = "muted" if muted else "unmuted"
            logger.info(f"✅ {action.capitalize()} track {track_sid} for participant {identity}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to mute/unmute participant {identity}: {e}")
            return False
    
    # Ingress Management
    async def create_ingress(self, room_name: str, participant_identity: str, 
                           participant_name: str, input_type: str = "RTMP_INPUT") -> Optional[Dict[str, Any]]:
        """Create an ingress endpoint"""
        try:
            request = lkapi.CreateIngressRequest(
                input_type=getattr(lkapi.IngressInput, input_type),
                name=f"ingress_{room_name}",
                room_name=room_name,
                participant_identity=participant_identity,
                participant_name=participant_name,
                url=f"rtmp://livekit-ingress:1935/x"
            )
            
            response = await self.api.ingress.create_ingress(request)
            
            ingress_info = {
                "ingress_id": response.ingress_id,
                "url": response.url,
                "stream_key": response.stream_key,
                "room_name": room_name,
                "participant_identity": participant_identity,
                "participant_name": participant_name
            }
            
            logger.info(f"✅ Created ingress for room {room_name}")
            logger.info(f"   URL: {response.url}")
            logger.info(f"   Stream Key: {response.stream_key}")
            
            return ingress_info
            
        except Exception as e:
            logger.error(f"❌ Failed to create ingress for {room_name}: {e}")
            return None
    
    async def list_ingress(self) -> List[Dict[str, Any]]:
        """List all ingress endpoints"""
        try:
            request = lkapi.ListIngressRequest()
            response = await self.api.ingress.list_ingress(request)
            
            ingress_list = []
            for ingress in response.items:
                ingress_info = {
                    "ingress_id": ingress.ingress_id,
                    "name": ingress.name,
                    "room_name": ingress.room_name,
                    "participant_identity": ingress.participant_identity,
                    "participant_name": ingress.participant_name,
                    "url": ingress.url,
                    "stream_key": ingress.stream_key,
                    "state": ingress.state.name if ingress.state else "UNKNOWN"
                }
                ingress_list.append(ingress_info)
            
            logger.info(f"📋 Found {len(ingress_list)} ingress endpoints")
            return ingress_list
            
        except Exception as e:
            logger.error(f"❌ Failed to list ingress: {e}")
            return []
    
    async def delete_ingress(self, ingress_id: str) -> bool:
        """Delete an ingress endpoint"""
        try:
            request = lkapi.DeleteIngressRequest(ingress_id=ingress_id)
            await self.api.ingress.delete_ingress(request)
            
            logger.info(f"✅ Deleted ingress {ingress_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to delete ingress {ingress_id}: {e}")
            return False
    
    # Token Management
    def create_token(self, room_name: str, identity: str, name: str, 
                    can_publish: bool = True, can_subscribe: bool = True,
                    can_publish_data: bool = True, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Create a JWT token for room access"""
        try:
            token = (
                lkapi.AccessToken(api_key=self.config.api_key, api_secret=self.config.api_secret)
                .with_identity(identity)
                .with_name(name)
                .with_grants(lkapi.VideoGrants(
                    room_join=True,
                    room=room_name,
                    can_publish=can_publish,
                    can_subscribe=can_subscribe,
                    can_publish_data=can_publish_data
                ))
                .with_metadata(json.dumps(metadata or {}))
                .to_jwt()
            )
            
            logger.info(f"🔑 Created token for {identity} in room {room_name}")
            return token
            
        except Exception as e:
            logger.error(f"❌ Failed to create token: {e}")
            raise
    
    # Event Handlers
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
    
    # Analytics and Monitoring
    async def get_room_analytics(self, room_name: str) -> Dict[str, Any]:
        """Get analytics for a room"""
        try:
            participants = await self.list_participants(room_name)
            room = await self.get_room(room_name)
            
            analytics = {
                "room_name": room_name,
                "total_participants": len(participants),
                "publishers": len([p for p in participants if p.is_publisher]),
                "subscribers": len([p for p in participants if not p.is_publisher]),
                "total_tracks": sum(len(p.tracks) for p in participants),
                "room_creation_time": room.creation_time.isoformat() if room else None,
                "participants": [
                    {
                        "identity": p.identity,
                        "name": p.name,
                        "is_publisher": p.is_publisher,
                        "track_count": len(p.tracks),
                        "joined_at": p.joined_at.isoformat()
                    }
                    for p in participants
                ]
            }
            
            return analytics
            
        except Exception as e:
            logger.error(f"❌ Failed to get analytics for {room_name}: {e}")
            return {}
    
    # Utility Methods
    async def health_check(self) -> Dict[str, Any]:
        """Perform a health check on LiveKit services"""
        try:
            start_time = time.time()
            
            # Test API connection
            rooms = await self.list_rooms()
            api_response_time = time.time() - start_time
            
            health = {
                "status": "healthy",
                "api_connected": True,
                "api_response_time_ms": round(api_response_time * 1000, 2),
                "active_rooms": len(rooms),
                "timestamp": datetime.now().isoformat()
            }
            
            logger.info(f"✅ Health check passed: {health}")
            return health
            
        except Exception as e:
            logger.error(f"❌ Health check failed: {e}")
            return {
                "status": "unhealthy",
                "api_connected": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


# Example usage and testing
async def main():
    """Example usage of LiveKitManager"""
    config = LiveKitConfig(
        ws_url="ws://127.0.0.1:7880",
        api_key="devkey",
        api_secret="secret"
    )
    
    async with LiveKitManager(config) as manager:
        # Health check
        health = await manager.health_check()
        print(f"Health: {health}")
        
        # List rooms
        rooms = await manager.list_rooms()
        print(f"Rooms: {[r.name for r in rooms]}")
        
        # Create a test room
        room = await manager.create_room("test_room", {"description": "Test room"})
        if room:
            print(f"Created room: {room.name}")
            
            # Create ingress
            ingress = await manager.create_ingress(
                room_name="test_room",
                participant_identity="test_participant",
                participant_name="Test Participant"
            )
            if ingress:
                print(f"Created ingress: {ingress['url']}")
                print(f"Stream key: {ingress['stream_key']}")
            
            # Get analytics
            analytics = await manager.get_room_analytics("test_room")
            print(f"Analytics: {analytics}")


if __name__ == "__main__":
    asyncio.run(main())
