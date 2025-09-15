#!/usr/bin/env python3
"""
LiveKit API Integration Example
Demonstrates comprehensive usage of the LiveKit API and SDK
"""

import asyncio
import json
import time
from datetime import datetime
from typing import Dict, Any

from livekit_manager import LiveKitManager, LiveKitConfig, RoomInfo, ParticipantInfo
from stream_processor import StreamProcessor, ProcessingConfig
from loguru import logger


async def demo_room_management():
    """Demonstrate room management features"""
    logger.info("🏠 Room Management Demo")
    print("=" * 50)
    
    config = LiveKitConfig(
        ws_url="ws://127.0.0.1:7880",
        api_key="devkey",
        api_secret="secret"
    )
    
    async with LiveKitManager(config) as manager:
        # Health check
        health = await manager.health_check()
        logger.info(f"Health check: {health}")
        
        # List existing rooms
        rooms = await manager.list_rooms()
        logger.info(f"Found {len(rooms)} existing rooms")
        
        # Create a demo room
        room = await manager.create_room(
            "demo_room",
            metadata={"description": "Demo room for API testing", "created_by": "example_script"}
        )
        if room:
            logger.info(f"✅ Created room: {room.name}")
            
            # Get room analytics
            analytics = await manager.get_room_analytics("demo_room")
            logger.info(f"Room analytics: {analytics}")
            
            # Create an ingress for the room
            ingress = await manager.create_ingress(
                room_name="demo_room",
                participant_identity="demo_participant",
                participant_name="Demo Participant"
            )
            if ingress:
                logger.info(f"✅ Created ingress: {ingress['url']}")
                logger.info(f"Stream key: {ingress['stream_key']}")
            
            # List all ingress endpoints
            ingress_list = await manager.list_ingress()
            logger.info(f"Total ingress endpoints: {len(ingress_list)}")
            
            # Clean up - delete the demo room
            await manager.delete_room("demo_room")
            logger.info("✅ Cleaned up demo room")


async def demo_stream_processing():
    """Demonstrate stream processing features"""
    logger.info("🎬 Stream Processing Demo")
    print("=" * 50)
    
    # Configuration
    livekit_config = LiveKitConfig(
        ws_url="ws://127.0.0.1:7880",
        api_key="devkey",
        api_secret="secret"
    )
    
    processing_config = ProcessingConfig(
        save_frames=True,
        frame_save_interval=60,  # Save every 60 frames
        display_window=True,
        window_name="LiveKit Demo",
        ai_processing=True,
        analytics_enabled=True
    )
    
    # Create stream processor
    processor = StreamProcessor(processing_config, livekit_config)
    
    # Set up event handlers
    def on_frame_processed(frame_info):
        if frame_info.frame_number % 30 == 0:  # Log every 30 frames
            logger.info(f"📊 Processed frame {frame_info.frame_number}, "
                       f"processing time: {frame_info.processing_time_ms:.2f}ms")
    
    def on_track_subscribed(track, publication, participant):
        logger.info(f"📹 New video track subscribed: {publication.sid} from {participant.identity}")
    
    processor.on_event("frame_processed", on_frame_processed)
    processor.on_event("track_subscribed", on_track_subscribed)
    
    try:
        # Connect to room (assuming test_room exists with active stream)
        await processor.connect("test_room", "demo_processor")
        
        # Process for 10 seconds
        logger.info("🎬 Processing video stream for 10 seconds...")
        await asyncio.sleep(10)
        
        # Get analytics
        analytics = processor.get_analytics()
        logger.info(f"📊 Processing analytics: {analytics}")
        
    except Exception as e:
        logger.error(f"Stream processing demo failed: {e}")
    finally:
        await processor.disconnect()


async def demo_participant_management():
    """Demonstrate participant management features"""
    logger.info("👥 Participant Management Demo")
    print("=" * 50)
    
    config = LiveKitConfig(
        ws_url="ws://127.0.0.1:7880",
        api_key="devkey",
        api_secret="secret"
    )
    
    async with LiveKitManager(config) as manager:
        # List participants in test_room
        participants = await manager.list_participants("test_room")
        logger.info(f"Found {len(participants)} participants in test_room")
        
        for participant in participants:
            logger.info(f"  - {participant.identity} ({participant.name}) - "
                       f"{'Publisher' if participant.is_publisher else 'Subscriber'} - "
                       f"{len(participant.tracks)} tracks")
        
        # Create tokens for different roles
        publisher_token = manager.create_token(
            room_name="test_room",
            identity="demo_publisher",
            name="Demo Publisher",
            can_publish=True,
            can_subscribe=True,
            can_publish_data=True
        )
        
        subscriber_token = manager.create_token(
            room_name="test_room",
            identity="demo_subscriber",
            name="Demo Subscriber",
            can_publish=False,
            can_subscribe=True,
            can_publish_data=False
        )
        
        logger.info("✅ Created tokens for different participant roles")
        logger.info(f"Publisher token length: {len(publisher_token)}")
        logger.info(f"Subscriber token length: {len(subscriber_token)}")


async def demo_ingress_management():
    """Demonstrate ingress management features"""
    logger.info("📡 Ingress Management Demo")
    print("=" * 50)
    
    config = LiveKitConfig(
        ws_url="ws://127.0.0.1:7880",
        api_key="devkey",
        api_secret="secret"
    )
    
    async with LiveKitManager(config) as manager:
        # Create multiple ingress endpoints
        ingress_configs = [
            {
                "room_name": "room_1",
                "participant_identity": "streamer_1",
                "participant_name": "Streamer 1"
            },
            {
                "room_name": "room_2", 
                "participant_identity": "streamer_2",
                "participant_name": "Streamer 2"
            }
        ]
        
        created_ingress = []
        for config_data in ingress_configs:
            ingress = await manager.create_ingress(**config_data)
            if ingress:
                created_ingress.append(ingress)
                logger.info(f"✅ Created ingress for {config_data['room_name']}: {ingress['stream_key']}")
        
        # List all ingress endpoints
        all_ingress = await manager.list_ingress()
        logger.info(f"Total ingress endpoints: {len(all_ingress)}")
        
        # Clean up - delete created ingress
        for ingress in created_ingress:
            await manager.delete_ingress(ingress['ingress_id'])
            logger.info(f"✅ Deleted ingress: {ingress['ingress_id']}")


async def demo_analytics_and_monitoring():
    """Demonstrate analytics and monitoring features"""
    logger.info("📊 Analytics and Monitoring Demo")
    print("=" * 50)
    
    config = LiveKitConfig(
        ws_url="ws://127.0.0.1:7880",
        api_key="devkey",
        api_secret="secret"
    )
    
    async with LiveKitManager(config) as manager:
        # Get comprehensive analytics for all rooms
        rooms = await manager.list_rooms()
        
        for room in rooms:
            analytics = await manager.get_room_analytics(room.name)
            logger.info(f"\n📊 Analytics for {room.name}:")
            logger.info(f"  Participants: {analytics.get('total_participants', 0)}")
            logger.info(f"  Publishers: {analytics.get('publishers', 0)}")
            logger.info(f"  Subscribers: {analytics.get('subscribers', 0)}")
            logger.info(f"  Total tracks: {analytics.get('total_tracks', 0)}")
            
            if analytics.get('participants'):
                logger.info("  Participant details:")
                for p in analytics['participants']:
                    logger.info(f"    - {p['identity']}: {p['track_count']} tracks, "
                               f"{'Publisher' if p['is_publisher'] else 'Subscriber'}")
        
        # Health check
        health = await manager.health_check()
        logger.info(f"\n🏥 System health: {health}")


async def main():
    """Main demo function"""
    logger.info("🚀 Starting LiveKit API Integration Demo")
    print("=" * 70)
    
    try:
        # Run all demos
        await demo_room_management()
        await asyncio.sleep(1)
        
        await demo_participant_management()
        await asyncio.sleep(1)
        
        await demo_ingress_management()
        await asyncio.sleep(1)
        
        await demo_analytics_and_monitoring()
        await asyncio.sleep(1)
        
        # Note: Stream processing demo requires an active video stream
        # Uncomment the line below if you have an active stream
        # await demo_stream_processing()
        
        logger.info("✅ Demo completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())








