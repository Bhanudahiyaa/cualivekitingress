import subprocess
import re
import time
import asyncio
import sys
import os

# Add the cua-livekit directory to the path to import ik.py
sys.path.append(os.path.join(os.path.dirname(__file__), 'cua-livekit'))

try:
    from ik import list_rooms, discover_room_name
    LIVEKIT_AVAILABLE = True
except ImportError:
    LIVEKIT_AVAILABLE = False
    print("⚠️ LiveKit API not available, falling back to log analysis only")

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

def run_ffmpeg():
    print("▶️ Running ffmpeg test stream...")
    result = subprocess.run(FFMPEG_CMD, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        print(f"⚠️ FFmpeg exited with code {result.returncode}")
        print("FFmpeg stderr:", result.stderr[:200])
    return result

def get_logs(container):
    try:
        logs = subprocess.check_output(["docker", "logs", container], text=True)
        return logs
    except subprocess.CalledProcessError:
        return ""

def check_logs_success(logs_ingress, logs_server):
    """Check logs for success indicators"""
    success = {
        "ingress_started": bool(re.search(r"ingress started|Publisher accepted|key frame found|GST pipeline started", logs_ingress)),
        "participant": bool(re.search(r"participant active|participant joined|participant connected|new participant joined", logs_server)),
        "track": bool(re.search(r"mediaTrack published|track published|simulcast track published", logs_server)),
        "room_activity": bool(re.search(r"room.*test_room|room.*participants|num_participants|num_publishers", logs_server)),
    }
    return success

async def check_livekit_api():
    """Check LiveKit API for active rooms and participants"""
    if not LIVEKIT_AVAILABLE:
        return {"api_check": False, "rooms": 0, "participants": 0}
    
    try:
        ws_url = "ws://127.0.0.1:7880"
        api_key = "devkey"
        api_secret = "secret"
        
        # List rooms to see if test_room exists and has participants
        rooms = await list_rooms(ws_url, api_key, api_secret)
        
        test_room = None
        for room in rooms.rooms:
            if room.name == "test_room":
                test_room = room
                break
        
        if test_room:
            return {
                "api_check": True,
                "rooms": len(rooms.rooms),
                "test_room_participants": test_room.num_participants,
                "test_room_publishers": test_room.num_publishers,
                "room_found": True
            }
        else:
            return {
                "api_check": True,
                "rooms": len(rooms.rooms),
                "test_room_participants": 0,
                "test_room_publishers": 0,
                "room_found": False
            }
    except Exception as e:
        return {"api_check": False, "error": str(e)}

def main():
    print("🚀 Starting comprehensive stream validation...")
    
    # Run ffmpeg
    ffmpeg_result = run_ffmpeg()
    time.sleep(3)  # give some time for logs to flush and stream to process

    # Get logs
    logs_ingress = get_logs("livekit-ingress")
    logs_server = get_logs("livekit-server")

    # Check logs for success indicators
    log_success = check_logs_success(logs_ingress, logs_server)

    # Check LiveKit API
    api_result = asyncio.run(check_livekit_api())

    print("\n" + "="*50)
    print("📊 STREAM VALIDATION SUMMARY")
    print("="*50)
    
    print("\n🔍 FFmpeg Status:")
    print(f"  Exit code: {ffmpeg_result.returncode}")
    if ffmpeg_result.returncode == 0:
        print("  ✅ FFmpeg completed successfully")
    else:
        print("  ❌ FFmpeg had issues")
        print(f"  Error: {ffmpeg_result.stderr[:100]}...")

    print("\n📋 Log Analysis:")
    print(f"  Ingress received RTMP: {'✅' if log_success['ingress_started'] else '❌'}")
    print(f"  Participant connected: {'✅' if log_success['participant'] else '❌'}")
    print(f"  Track published: {'✅' if log_success['track'] else '❌'}")
    print(f"  Room activity detected: {'✅' if log_success['room_activity'] else '❌'}")

    if api_result["api_check"]:
        print("\n🌐 LiveKit API Check:")
        print(f"  Total rooms: {api_result['rooms']}")
        if api_result.get("room_found"):
            print(f"  test_room participants: {api_result['test_room_participants']}")
            print(f"  test_room publishers: {api_result['test_room_publishers']}")
            if api_result['test_room_participants'] > 0:
                print("  ✅ Stream is live in LiveKit room!")
            else:
                print("  ⚠️ Room exists but no participants")
        else:
            print("  ❌ test_room not found")
    else:
        print("\n🌐 LiveKit API Check: ❌ (API not available)")

    # Final verdict
    print("\n" + "="*50)
    if (log_success['ingress_started'] and log_success['track'] and 
        api_result.get("test_room_participants", 0) > 0):
        print("🎉 SUCCESS: Stream is fully published and active in LiveKit!")
    elif log_success['ingress_started'] and log_success['track']:
        print("✅ PARTIAL: Stream published but may need time to appear in API")
    else:
        print("❌ FAILED: Stream did not publish successfully")
        print("\n🔧 Troubleshooting tips:")
        print("  - Check if all containers are running: docker ps")
        print("  - Check ingress logs: docker logs livekit-ingress")
        print("  - Check server logs: docker logs livekit-server")

if __name__ == "__main__":
    main()
