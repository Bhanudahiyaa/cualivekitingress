#!/usr/bin/env python3
"""
Enhanced Stream Checker using LiveKit API
Comprehensive stream validation with both log analysis and API verification
"""

import asyncio
import subprocess
import re
import time
import sys
import os
from datetime import datetime
from typing import Dict, Any, Optional

# Add the cua-livekit directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'cua-livekit'))

from livekit_manager import LiveKitManager, LiveKitConfig
from loguru import logger

# FFmpeg command for testing
FFMPEG_CMD = [
    "ffmpeg",
    "-re",
    "-stream_loop", "1",
    "-i", "/tmp/test.mp4",
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-tune", "zerolatency",
    "-b:v", "800k",
    "-maxrate", "800k",
    "-bufsize", "1600k",
    "-t", "5",  # stream for 5 seconds
    "-f", "flv",
    "rtmp://127.0.0.1:1935/x/Q2vosRqSEMha"
]

class EnhancedStreamChecker:
    """Enhanced stream checker using LiveKit API"""
    
    def __init__(self, config: LiveKitConfig):
        self.config = config
        self.manager = LiveKitManager(config)
        
    def run_ffmpeg(self) -> subprocess.CompletedProcess:
        """Run FFmpeg test stream"""
        logger.info("▶️ Running ffmpeg test stream...")
        try:
            result = subprocess.run(FFMPEG_CMD, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if result.returncode != 0:
                logger.warning(f"FFmpeg exited with code {result.returncode}")
                logger.debug(f"FFmpeg stderr: {result.stderr}")
            return result
        except Exception as e:
            logger.error(f"Failed to run FFmpeg: {e}")
            return subprocess.CompletedProcess(FFMPEG_CMD, 1, "", str(e))
    
    def get_logs(self, container: str) -> str:
        """Get container logs"""
        try:
            logs = subprocess.check_output(["docker", "logs", container], text=True)
            return logs
        except subprocess.CalledProcessError as e:
            logger.warning(f"Failed to get logs for {container}: {e}")
            return ""
    
    def check_logs_success(self, logs_ingress: str, logs_server: str) -> Dict[str, bool]:
        """Check logs for success indicators"""
        success = {
            "ingress_started": bool(re.search(r"ingress started|Publisher accepted|key frame found|GST pipeline started", logs_ingress)),
            "participant": bool(re.search(r"participant active|participant joined|participant connected|new participant joined", logs_server)),
            "track": bool(re.search(r"mediaTrack published|track published|simulcast track published", logs_server)),
            "room_activity": bool(re.search(r"room.*test_room|room.*participants|num_participants|num_publishers", logs_server)),
        }
        return success
    
    async def check_api_status(self, room_name: str = "test_room") -> Dict[str, Any]:
        """Check stream status using LiveKit API"""
        try:
            async with self.manager:
                # Get room info
                room = await self.manager.get_room(room_name)
                if not room:
                    return {"room_exists": False, "participants": 0, "publishers": 0}
                
                # Get participants
                participants = await self.manager.list_participants(room_name)
                
                # Get analytics
                analytics = await self.manager.get_room_analytics(room_name)
                
                return {
                    "room_exists": True,
                    "room_name": room.name,
                    "participants": len(participants),
                    "publishers": len([p for p in participants if p.is_publisher]),
                    "total_tracks": sum(len(p.tracks) for p in participants),
                    "analytics": analytics
                }
                
        except Exception as e:
            logger.error(f"Failed to check API status: {e}")
            return {"error": str(e)}
    
    async def run_comprehensive_check(self, room_name: str = "test_room") -> Dict[str, Any]:
        """Run comprehensive stream check"""
        logger.info("🔍 Starting comprehensive stream check...")
        
        # Run FFmpeg stream
        ffmpeg_result = self.run_ffmpeg()
        
        # Wait for processing
        logger.info("⏳ Waiting for stream processing...")
        await asyncio.sleep(3)
        
        # Check logs
        logs_ingress = self.get_logs("livekit-ingress")
        logs_server = self.get_logs("livekit-server")
        log_success = self.check_logs_success(logs_ingress, logs_server)
        
        # Check API status
        api_status = await self.check_api_status(room_name)
        
        # Compile results
        results = {
            "timestamp": datetime.now().isoformat(),
            "ffmpeg_result": {
                "returncode": ffmpeg_result.returncode,
                "success": ffmpeg_result.returncode == 0
            },
            "log_checks": log_success,
            "api_status": api_status,
            "overall_success": False
        }
        
        # Determine overall success
        log_success_count = sum(log_success.values())
        api_success = api_status.get("room_exists", False) and api_status.get("publishers", 0) > 0
        ffmpeg_success = ffmpeg_result.returncode == 0
        
        results["overall_success"] = ffmpeg_success and log_success_count >= 2 and api_success
        
        return results
    
    def print_results(self, results: Dict[str, Any]):
        """Print formatted results"""
        print("\n" + "="*70)
        print("🎬 ENHANCED STREAM CHECK RESULTS")
        print("="*70)
        
        # FFmpeg status
        print("\n🎥 FFmpeg Status:")
        ffmpeg = results['ffmpeg_result']
        print(f"  Exit code: {ffmpeg['returncode']}")
        print(f"  Status: {'✅ Success' if ffmpeg['success'] else '❌ Failed'}")
        
        # Log checks
        print("\n📋 Log Analysis:")
        print(f"  Ingress received RTMP: {'✅' if results['log_checks']['ingress_started'] else '❌'}")
        print(f"  Participant connected: {'✅' if results['log_checks']['participant'] else '❌'}")
        print(f"  Track published: {'✅' if results['log_checks']['track'] else '❌'}")
        print(f"  Room activity: {'✅' if results['log_checks']['room_activity'] else '❌'}")
        
        # API status
        print("\n🔌 LiveKit API Status:")
        if results['api_status'].get('error'):
            print(f"  API Error: ❌ {results['api_status']['error']}")
        else:
            print(f"  Room exists: {'✅' if results['api_status'].get('room_exists') else '❌'}")
            print(f"  Participants: {results['api_status'].get('participants', 0)}")
            print(f"  Publishers: {results['api_status'].get('publishers', 0)}")
            print(f"  Total tracks: {results['api_status'].get('total_tracks', 0)}")
            
            # Show participant details if available
            analytics = results['api_status'].get('analytics', {})
            if analytics.get('participants'):
                print(f"\n  👥 Participant Details:")
                for p in analytics['participants']:
                    role = "Publisher" if p['is_publisher'] else "Subscriber"
                    print(f"    - {p['identity']} ({p['name']}) - {role} - {p['track_count']} tracks")
        
        # Overall result
        print(f"\n🎯 Overall Status: {'✅ SUCCESS' if results['overall_success'] else '❌ FAILED'}")
        
        if results['overall_success']:
            print("\n🎉 Stream is working perfectly!")
            print("   ✅ FFmpeg stream completed successfully")
            print("   ✅ RTMP stream received by ingress")
            print("   ✅ LiveKit room has active participants")
            print("   ✅ Video tracks are being published")
        else:
            print("\n⚠️ Stream issues detected:")
            if not results['ffmpeg_result']['success']:
                print("   ❌ FFmpeg stream failed")
            if not results['log_checks']['ingress_started']:
                print("   ❌ RTMP stream not received by ingress")
            if not results['api_status'].get('publishers', 0):
                print("   ❌ No publishers in LiveKit room")
            if not results['log_checks']['track']:
                print("   ❌ Video tracks not published")
        
        print(f"\n⏰ Check completed at: {results['timestamp']}")
        
        # Troubleshooting tips
        if not results['overall_success']:
            print("\n🔧 Troubleshooting Tips:")
            print("  1. Check container status: docker ps")
            print("  2. Check ingress logs: docker logs livekit-ingress")
            print("  3. Check server logs: docker logs livekit-server")
            print("  4. Verify network connectivity: docker network ls")
            print("  5. Test RTMP endpoint: ffmpeg -i rtmp://127.0.0.1:1935/x/test -t 3 -f null -")


async def main():
    """Main function"""
    # Configuration
    config = LiveKitConfig(
        ws_url="ws://127.0.0.1:7880",
        api_key="devkey",
        api_secret="secret"
    )
    
    # Create checker
    checker = EnhancedStreamChecker(config)
    
    # Run comprehensive check
    results = await checker.run_comprehensive_check("test_room")
    
    # Print results
    checker.print_results(results)
    
    # Exit with appropriate code
    sys.exit(0 if results['overall_success'] else 1)


if __name__ == "__main__":
    asyncio.run(main())








