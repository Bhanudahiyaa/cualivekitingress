#!/usr/bin/env python3
"""
LiveKit CLI - Comprehensive command-line interface for LiveKit management
Provides easy access to all LiveKit functionality through a unified CLI
"""

import asyncio
import argparse
import json
import sys
import time
from datetime import datetime
from typing import Dict, Any, Optional
import logging

from loguru import logger
from livekit_manager import LiveKitManager, LiveKitConfig, RoomInfo, ParticipantInfo
from stream_processor import StreamProcessor, ProcessingConfig


class LiveKitCLI:
    """Command-line interface for LiveKit management"""
    
    def __init__(self):
        self.config = None
        self.manager = None
        
    def setup_logging(self, verbose: bool = False):
        """Setup logging configuration"""
        if verbose:
            logger.remove()
            logger.add(sys.stderr, level="DEBUG")
        else:
            logger.remove()
            logger.add(sys.stderr, level="INFO")
    
    def load_config(self, config_file: Optional[str] = None) -> LiveKitConfig:
        """Load LiveKit configuration"""
        if config_file:
            try:
                with open(config_file, 'r') as f:
                    config_data = json.load(f)
                return LiveKitConfig(**config_data)
            except Exception as e:
                logger.error(f"Failed to load config file {config_file}: {e}")
                sys.exit(1)
        else:
            # Default configuration
            return LiveKitConfig(
                ws_url="ws://127.0.0.1:7880",
                api_key="devkey",
                api_secret="secret"
            )
    
    async def cmd_rooms(self, args):
        """List rooms command"""
        async with LiveKitManager(self.config) as manager:
            rooms = await manager.list_rooms()
            
            if not rooms:
                print("No active rooms found.")
                return
            
            print(f"\n📋 Active Rooms ({len(rooms)}):")
            print("-" * 80)
            print(f"{'Name':<20} {'SID':<20} {'Participants':<12} {'Publishers':<12} {'Created':<20}")
            print("-" * 80)
            
            for room in rooms:
                print(f"{room.name:<20} {room.sid:<20} {room.num_participants:<12} "
                      f"{room.num_publishers:<12} {room.creation_time.strftime('%Y-%m-%d %H:%M:%S'):<20}")
    
    async def cmd_create_room(self, args):
        """Create room command"""
        async with LiveKitManager(self.config) as manager:
            metadata = {}
            if args.metadata:
                try:
                    metadata = json.loads(args.metadata)
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON metadata: {e}")
                    return
            
            room = await manager.create_room(args.name, metadata)
            if room:
                print(f"✅ Created room: {room.name} (SID: {room.sid})")
            else:
                print("❌ Failed to create room")
    
    async def cmd_delete_room(self, args):
        """Delete room command"""
        async with LiveKitManager(self.config) as manager:
            success = await manager.delete_room(args.name)
            if success:
                print(f"✅ Deleted room: {args.name}")
            else:
                print(f"❌ Failed to delete room: {args.name}")
    
    async def cmd_participants(self, args):
        """List participants command"""
        async with LiveKitManager(self.config) as manager:
            participants = await manager.list_participants(args.room)
            
            if not participants:
                print(f"No participants found in room: {args.room}")
                return
            
            print(f"\n👥 Participants in {args.room} ({len(participants)}):")
            print("-" * 100)
            print(f"{'Identity':<20} {'Name':<20} {'SID':<20} {'Publisher':<10} {'Tracks':<8} {'Joined':<20}")
            print("-" * 100)
            
            for participant in participants:
                print(f"{participant.identity:<20} {participant.name:<20} {participant.sid:<20} "
                      f"{'Yes' if participant.is_publisher else 'No':<10} {len(participant.tracks):<8} "
                      f"{participant.joined_at.strftime('%Y-%m-%d %H:%M:%S'):<20}")
    
    async def cmd_ingress(self, args):
        """Ingress management commands"""
        async with LiveKitManager(self.config) as manager:
            if args.action == "create":
                ingress = await manager.create_ingress(
                    room_name=args.room,
                    participant_identity=args.identity,
                    participant_name=args.participant_name
                )
                if ingress:
                    print(f"✅ Created ingress:")
                    print(f"   URL: {ingress['url']}")
                    print(f"   Stream Key: {ingress['stream_key']}")
                    print(f"   Room: {ingress['room_name']}")
                    print(f"   Participant: {ingress['participant_identity']}")
                else:
                    print("❌ Failed to create ingress")
            
            elif args.action == "list":
                ingress_list = await manager.list_ingress()
                
                if not ingress_list:
                    print("No ingress endpoints found.")
                    return
                
                print(f"\n📡 Ingress Endpoints ({len(ingress_list)}):")
                print("-" * 120)
                print(f"{'ID':<15} {'Name':<20} {'Room':<15} {'Participant':<20} {'State':<10} {'URL':<40}")
                print("-" * 120)
                
                for ingress in ingress_list:
                    print(f"{ingress['ingress_id']:<15} {ingress['name']:<20} {ingress['room_name']:<15} "
                          f"{ingress['participant_identity']:<20} {ingress['state']:<10} {ingress['url']:<40}")
            
            elif args.action == "delete":
                success = await manager.delete_ingress(args.ingress_id)
                if success:
                    print(f"✅ Deleted ingress: {args.ingress_id}")
                else:
                    print(f"❌ Failed to delete ingress: {args.ingress_id}")
    
    async def cmd_analytics(self, args):
        """Room analytics command"""
        async with LiveKitManager(self.config) as manager:
            analytics = await manager.get_room_analytics(args.room)
            
            if not analytics:
                print(f"❌ Failed to get analytics for room: {args.room}")
                return
            
            print(f"\n📊 Analytics for room: {args.room}")
            print("=" * 50)
            print(f"Total Participants: {analytics['total_participants']}")
            print(f"Publishers: {analytics['publishers']}")
            print(f"Subscribers: {analytics['subscribers']}")
            print(f"Total Tracks: {analytics['total_tracks']}")
            print(f"Room Created: {analytics['room_creation_time']}")
            
            if analytics['participants']:
                print(f"\n👥 Participants:")
                for p in analytics['participants']:
                    print(f"  - {p['identity']} ({p['name']}) - "
                          f"{'Publisher' if p['is_publisher'] else 'Subscriber'} - "
                          f"{p['track_count']} tracks - Joined: {p['joined_at']}")
    
    async def cmd_health(self, args):
        """Health check command"""
        async with LiveKitManager(self.config) as manager:
            health = await manager.health_check()
            
            print(f"\n🏥 LiveKit Health Check")
            print("=" * 30)
            print(f"Status: {'✅ Healthy' if health['status'] == 'healthy' else '❌ Unhealthy'}")
            print(f"API Connected: {'✅ Yes' if health['api_connected'] else '❌ No'}")
            print(f"Response Time: {health.get('api_response_time_ms', 'N/A')}ms")
            print(f"Active Rooms: {health.get('active_rooms', 0)}")
            print(f"Timestamp: {health['timestamp']}")
            
            if health['status'] != 'healthy':
                print(f"Error: {health.get('error', 'Unknown error')}")
    
    async def cmd_stream(self, args):
        """Stream processing command"""
        # Load processing configuration
        processing_config = ProcessingConfig(
            save_frames=args.save_frames,
            frame_save_interval=args.save_interval,
            display_window=not args.no_window,
            window_name=args.window_name,
            ai_processing=args.ai_processing,
            analytics_enabled=True
        )
        
        # Create stream processor
        processor = StreamProcessor(processing_config, self.config)
        
        # Set up event handlers
        def on_frame_processed(frame_info):
            if args.verbose and frame_info.frame_number % 30 == 0:
                logger.info(f"📊 Processed frame {frame_info.frame_number}, "
                           f"processing time: {frame_info.processing_time_ms:.2f}ms")
        
        processor.on_event("frame_processed", on_frame_processed)
        
        try:
            # Connect to room
            await processor.connect(args.room, args.identity)
            
            # Wait for processing
            logger.info(f"🎬 Processing video stream from room: {args.room}")
            logger.info("Press 'q' in the video window to quit")
            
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
    
    async def run(self):
        """Main CLI runner"""
        parser = argparse.ArgumentParser(description="LiveKit Management CLI")
        parser.add_argument("--config", help="Configuration file path")
        parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
        
        subparsers = parser.add_subparsers(dest="command", help="Available commands")
        
        # Rooms commands
        rooms_parser = subparsers.add_parser("rooms", help="List rooms")
        
        create_room_parser = subparsers.add_parser("create-room", help="Create a room")
        create_room_parser.add_argument("name", help="Room name")
        create_room_parser.add_argument("--metadata", help="Room metadata (JSON)")
        
        delete_room_parser = subparsers.add_parser("delete-room", help="Delete a room")
        delete_room_parser.add_argument("name", help="Room name")
        
        # Participants commands
        participants_parser = subparsers.add_parser("participants", help="List participants")
        participants_parser.add_argument("room", help="Room name")
        
        # Ingress commands
        ingress_parser = subparsers.add_parser("ingress", help="Ingress management")
        ingress_subparsers = ingress_parser.add_subparsers(dest="action", help="Ingress actions")
        
        create_ingress_parser = ingress_subparsers.add_parser("create", help="Create ingress")
        create_ingress_parser.add_argument("room", help="Room name")
        create_ingress_parser.add_argument("--identity", default="ingress_participant", help="Participant identity")
        create_ingress_parser.add_argument("--participant-name", default="Ingress Participant", help="Participant name")
        
        list_ingress_parser = ingress_subparsers.add_parser("list", help="List ingress endpoints")
        
        delete_ingress_parser = ingress_subparsers.add_parser("delete", help="Delete ingress")
        delete_ingress_parser.add_argument("ingress_id", help="Ingress ID")
        
        # Analytics commands
        analytics_parser = subparsers.add_parser("analytics", help="Room analytics")
        analytics_parser.add_argument("room", help="Room name")
        
        # Health check
        health_parser = subparsers.add_parser("health", help="Health check")
        
        # Stream processing
        stream_parser = subparsers.add_parser("stream", help="Process video stream")
        stream_parser.add_argument("room", help="Room name")
        stream_parser.add_argument("--identity", default="stream_processor", help="Participant identity")
        stream_parser.add_argument("--save-frames", action="store_true", help="Save frames to disk")
        stream_parser.add_argument("--save-interval", type=int, default=30, help="Frame save interval")
        stream_parser.add_argument("--no-window", action="store_true", help="Run headless")
        stream_parser.add_argument("--window-name", default="LiveKit Stream", help="Window name")
        stream_parser.add_argument("--ai-processing", action="store_true", help="Enable AI processing")
        
        args = parser.parse_args()
        
        if not args.command:
            parser.print_help()
            return
        
        # Setup logging
        self.setup_logging(args.verbose)
        
        # Load configuration
        self.config = self.load_config(args.config)
        
        # Run command
        try:
            if args.command == "rooms":
                await self.cmd_rooms(args)
            elif args.command == "create-room":
                await self.cmd_create_room(args)
            elif args.command == "delete-room":
                await self.cmd_delete_room(args)
            elif args.command == "participants":
                await self.cmd_participants(args)
            elif args.command == "ingress":
                await self.cmd_ingress(args)
            elif args.command == "analytics":
                await self.cmd_analytics(args)
            elif args.command == "health":
                await self.cmd_health(args)
            elif args.command == "stream":
                await self.cmd_stream(args)
            else:
                print(f"Unknown command: {args.command}")
                parser.print_help()
        
        except Exception as e:
            logger.error(f"Command failed: {e}")
            if args.verbose:
                import traceback
                traceback.print_exc()
            sys.exit(1)


async def main():
    """Main entry point"""
    cli = LiveKitCLI()
    await cli.run()


if __name__ == "__main__":
    asyncio.run(main())








