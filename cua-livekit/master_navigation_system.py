#!/usr/bin/env python3
"""
Master Navigation System
Coordinates Playwright navigation, FFmpeg capture, and DSPy analysis
"""

import subprocess
import time
import os
import signal
import sys
import threading
from datetime import datetime

class MasterNavigationSystem:
    def __init__(self):
        self.stream_key = "Q2vosRqSEMha"
        self.rtmp_url = f"rtmp://127.0.0.1:1935/x/{self.stream_key}"
        self.record_path = "/tmp/navigation_session.mp4"
        self.frames_dir = "/tmp/frames"
        self.analysis_dir = "/tmp/analysis"
        
        # Container paths (files are created inside the container)
        self.container_record_path = "/tmp/navigation_session.mp4"
        self.container_frames_dir = "/tmp/frames"
        self.container_analysis_dir = "/tmp/analysis"
        
        # Process references
        self.ffmpeg_process = None
        self.dspy_process = None
        self.navigation_process = None
        
        # Create directories
        os.makedirs(self.frames_dir, exist_ok=True)
        os.makedirs(self.analysis_dir, exist_ok=True)
        
    def log(self, message):
        """Log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
        
    def start_ffmpeg_capture(self):
        """Start FFmpeg for desktop capture and recording"""
        self.log("🎥 Starting FFmpeg desktop capture...")
        
        # FFmpeg command for recording and frame extraction
        cmd = [
            "docker", "exec", "-i", "cua-ubuntu",
            "ffmpeg", "-y",
            "-f", "x11grab",
            "-framerate", "1",  # 1 FPS for frame extraction
            "-i", ":1",
            # Local recording
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-r", "30",  # 30 FPS for recording
            self.container_record_path,
            # Frame extraction for DSPy
            "-vf", "fps=1",
            os.path.join(self.container_frames_dir, "frame_%06d.jpg"),
            "-loglevel", "info"
        ]
        
        try:
            self.ffmpeg_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            self.log("✅ FFmpeg started successfully")
            return True
        except Exception as e:
            self.log(f"❌ Failed to start FFmpeg: {e}")
            return False
    
    def start_dspy_analysis(self):
        """Start DSPy worker for frame analysis"""
        self.log("🤖 Starting DSPy analysis worker...")
        
        try:
            self.dspy_process = subprocess.Popen(
                [sys.executable, "dspy_worker.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            self.log("✅ DSPy worker started successfully")
            return True
        except Exception as e:
            self.log(f"❌ Failed to start DSPy worker: {e}")
            return False
    
    def start_navigation(self):
        """Start Playwright navigation in container"""
        self.log("🌐 Starting Zineps navigation...")
        
        try:
            # Run navigation script in container
            self.navigation_process = subprocess.Popen([
                "docker", "exec", "-i", "cua-ubuntu",
                "python3", "/opt/cua/enhanced_navigation.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            
            self.log("✅ Navigation started successfully")
            return True
        except Exception as e:
            self.log(f"❌ Failed to start navigation: {e}")
            return False
    
    def monitor_processes(self, duration=120):
        """Monitor all processes for specified duration"""
        self.log(f"👀 Monitoring processes for {duration} seconds...")
        
        start_time = time.time()
        
        try:
            while time.time() - start_time < duration:
                # Check if any process died
                if self.ffmpeg_process and self.ffmpeg_process.poll() is not None:
                    self.log("⚠️ FFmpeg process ended")
                    break
                    
                if self.dspy_process and self.dspy_process.poll() is not None:
                    self.log("⚠️ DSPy process ended")
                    
                if self.navigation_process and self.navigation_process.poll() is not None:
                    self.log("✅ Navigation completed")
                    break
                
                # Print status every 10 seconds
                elapsed = int(time.time() - start_time)
                if elapsed % 10 == 0 and elapsed > 0:
                    self.log(f"⏱️ Running for {elapsed}s...")
                
                time.sleep(1)
                
        except KeyboardInterrupt:
            self.log("🛑 Interrupted by user")
    
    def stop_all_processes(self):
        """Stop all running processes"""
        self.log("🛑 Stopping all processes...")
        
        processes = [
            ("FFmpeg", self.ffmpeg_process),
            ("DSPy", self.dspy_process),
            ("Navigation", self.navigation_process)
        ]
        
        for name, process in processes:
            if process:
                try:
                    process.terminate()
                    process.wait(timeout=5)
                    self.log(f"✅ {name} stopped gracefully")
                except subprocess.TimeoutExpired:
                    process.kill()
                    self.log(f"⚠️ {name} force killed")
                except Exception as e:
                    self.log(f"❌ Error stopping {name}: {e}")
    
    def check_outputs(self):
        """Check and report on generated outputs"""
        self.log("📊 Checking outputs...")
        
        # Check recording file in container
        try:
            result = subprocess.run([
                "docker", "exec", "cua-ubuntu", "test", "-f", self.container_record_path
            ], capture_output=True, text=True)
            if result.returncode == 0:
                # Get file size
                size_result = subprocess.run([
                    "docker", "exec", "cua-ubuntu", "stat", "-c", "%s", self.container_record_path
                ], capture_output=True, text=True)
                size = int(size_result.stdout.strip()) if size_result.returncode == 0 else 0
                self.log(f"✅ Recording file: {self.container_record_path} ({size:,} bytes)")
            else:
                self.log(f"❌ Recording file not found: {self.container_record_path}")
        except Exception as e:
            self.log(f"❌ Error checking recording file: {e}")
        
        # Check frames directory in container
        try:
            result = subprocess.run([
                "docker", "exec", "cua-ubuntu", "ls", self.container_frames_dir
            ], capture_output=True, text=True)
            if result.returncode == 0:
                frame_files = [f for f in result.stdout.split('\n') if f.endswith('.jpg')]
                self.log(f"📸 Frames captured: {len(frame_files)}")
            else:
                self.log(f"❌ Frames directory not found: {self.container_frames_dir}")
        except Exception as e:
            self.log(f"❌ Error checking frames: {e}")
        
        # Check analysis directory in container
        try:
            result = subprocess.run([
                "docker", "exec", "cua-ubuntu", "ls", self.container_analysis_dir
            ], capture_output=True, text=True)
            if result.returncode == 0:
                analysis_files = result.stdout.split('\n')
                analysis_files = [f for f in analysis_files if f.strip()]
                self.log(f"📊 Analysis files: {len(analysis_files)}")
                
                # Check for analysis log
                log_result = subprocess.run([
                    "docker", "exec", "cua-ubuntu", "test", "-f", 
                    os.path.join(self.container_analysis_dir, 'navigation_analysis.json')
                ], capture_output=True, text=True)
                if log_result.returncode == 0:
                    self.log(f"📋 Analysis log: {os.path.join(self.container_analysis_dir, 'navigation_analysis.json')}")
            else:
                self.log(f"❌ Analysis directory not found: {self.container_analysis_dir}")
        except Exception as e:
            self.log(f"❌ Error checking analysis: {e}")
        
        # Check RTMP stream status
        self.log(f"🌐 RTMP stream: {self.rtmp_url}")
    
    def run_complete_session(self, duration=120):
        """Run the complete navigation session"""
        self.log("🚀 Starting Master Navigation System")
        self.log("=" * 60)
        
        try:
            # Start all components
            if not self.start_ffmpeg_capture():
                return False
                
            time.sleep(2)  # Let FFmpeg initialize
            
            if not self.start_dspy_analysis():
                return False
                
            time.sleep(1)  # Let DSPy initialize
            
            if not self.start_navigation():
                return False
            
            # Monitor everything
            self.monitor_processes(duration)
            
            self.log("✅ Session completed successfully!")
            
        except Exception as e:
            self.log(f"❌ Error during session: {e}")
        finally:
            self.stop_all_processes()
            self.check_outputs()
        
        return True

def main():
    print("🎯 Master Navigation System")
    print("This will:")
    print("  🌐 Navigate through Zineps.com like a human")
    print("  🎥 Capture desktop at 1 FPS while navigating")
    print("  🤖 Analyze each frame with DSPy AI")
    print("  📹 Record full navigation video")
    print("  📊 Generate detailed analysis reports")
    print()
    
    system = MasterNavigationSystem()
    
    try:
        success = system.run_complete_session(duration=120)  # 2 minutes
        if success:
            print("\n🎉 Navigation session completed successfully!")
            print(f"📹 Check recording: {system.record_path}")
            print(f"📊 Check analysis: {system.analysis_dir}")
        else:
            print("\n❌ Navigation session failed")
            return 1
    except KeyboardInterrupt:
        print("\n🛑 Session interrupted by user")
        system.stop_all_processes()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

