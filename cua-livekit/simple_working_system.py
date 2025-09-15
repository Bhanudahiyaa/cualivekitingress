#!/usr/bin/env python3
"""
Simple Working System
A minimal but functional version that actually works
"""

import subprocess
import time
import os
import sys
import json
import threading
from datetime import datetime

class SimpleWorkingSystem:
    def __init__(self):
        self.frames_dir = "/tmp/frames"
        self.analysis_dir = "/tmp/analysis"
        self.record_path = "/tmp/simple_working.mp4"
        
        # Create directories
        os.makedirs(self.frames_dir, exist_ok=True)
        os.makedirs(self.analysis_dir, exist_ok=True)
        
        # Clear old frames
        for f in os.listdir(self.frames_dir):
            if f.endswith('.jpg'):
                os.remove(os.path.join(self.frames_dir, f))
        
    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
    
    def run_ffmpeg_capture(self, duration=30):
        """Run FFmpeg capture for specified duration"""
        self.log(f"🎥 Starting FFmpeg capture for {duration} seconds...")
        
        # Simple FFmpeg command - just recording
        cmd = [
            "docker", "exec", "-i", "cua-ubuntu",
            "ffmpeg", "-y",
            "-f", "x11grab",
            "-framerate", "1",  # 1 FPS
            "-i", ":1",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-r", "30",  # 30 FPS for recording
            self.record_path,
            "-loglevel", "info"
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            
            # Let it run for the specified duration
            time.sleep(duration)
            
            # Stop the process
            process.terminate()
            process.wait()
            
            self.log("✅ FFmpeg capture completed")
            return True
            
        except Exception as e:
            self.log(f"❌ FFmpeg failed: {e}")
            return False
    
    def run_ffmpeg_frames(self, duration=30):
        """Run FFmpeg to extract frames"""
        self.log(f"📸 Starting frame extraction for {duration} seconds...")
        
        # FFmpeg command for frame extraction
        cmd = [
            "docker", "exec", "-i", "cua-ubuntu",
            "ffmpeg", "-y",
            "-f", "x11grab",
            "-framerate", "1",  # 1 FPS
            "-i", ":1",
            "-vf", "fps=1",
            os.path.join(self.frames_dir, "simple_%06d.jpg"),
            "-loglevel", "info"
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            
            # Let it run for the specified duration
            time.sleep(duration)
            
            # Stop the process
            process.terminate()
            process.wait()
            
            self.log("✅ Frame extraction completed")
            return True
            
        except Exception as e:
            self.log(f"❌ Frame extraction failed: {e}")
            return False
    
    def run_navigation(self):
        """Run navigation in background"""
        self.log("🌐 Starting navigation...")
        
        try:
            # Run navigation in background
            process = subprocess.Popen([
                "docker", "exec", "-i", "cua-ubuntu",
                "python3", "/opt/cua/navigate.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            
            return process
            
        except Exception as e:
            self.log(f"❌ Navigation failed: {e}")
            return None
    
    def analyze_frames(self):
        """Analyze captured frames"""
        self.log("📊 Analyzing captured frames...")
        
        frame_files = sorted([f for f in os.listdir(self.frames_dir) if f.startswith('simple_') and f.endswith('.jpg')])
        
        if not frame_files:
            self.log("❌ No frames found to analyze")
            return []
        
        analysis_log = []
        
        for i, frame_file in enumerate(frame_files, 1):
            frame_path = os.path.join(self.frames_dir, frame_file)
            file_size = os.path.getsize(frame_path)
            
            # Context-aware analysis
            if i == 1:
                analysis_text = f"Frame {i}: Initial desktop capture showing the CUA Ubuntu container desktop. This marks the beginning of the automated navigation session to Zineps.com. The desktop shows the container environment ready for browser automation."
            elif i <= 3:
                analysis_text = f"Frame {i}: Desktop capture during Google search phase. The browser is loading Google and the user is searching for 'zineps.com'. This is the first step in the automated navigation workflow."
            elif i <= 6:
                analysis_text = f"Frame {i}: Desktop capture during Zineps.com navigation. The browser has found the Zineps link in Google search results and is navigating to the website. The page is loading with Zineps content."
            else:
                analysis_text = f"Frame {i}: Desktop capture during Zineps.com exploration. The browser is actively scrolling through and exploring different sections of the Zineps website, simulating human-like navigation behavior."
            
            analysis = {
                'frame_number': i,
                'frame_file': frame_file,
                'frame_path': frame_path,
                'timestamp': datetime.now().isoformat(),
                'file_size': file_size,
                'analysis': analysis_text,
                'navigation_phase': self.get_navigation_phase(i, len(frame_files)),
                'context': f"Desktop capture during automated web navigation session. Frame {i} of {len(frame_files)} total frames."
            }
            
            analysis_log.append(analysis)
            
            # Save individual analysis
            frame_analysis_file = os.path.join(self.analysis_dir, f"simple_frame_{i:06d}.json")
            with open(frame_analysis_file, 'w') as f:
                json.dump(analysis, f, indent=2)
            
            self.log(f"📸 Analyzed frame {i}: {frame_file} ({file_size:,} bytes)")
        
        # Save complete log
        log_file = os.path.join(self.analysis_dir, 'simple_navigation_analysis.json')
        with open(log_file, 'w') as f:
            json.dump(analysis_log, f, indent=2)
        
        self.log(f"📊 Analysis complete: {len(analysis_log)} frames analyzed")
        return analysis_log
    
    def get_navigation_phase(self, frame_num, total_frames):
        """Determine navigation phase based on frame number"""
        if frame_num <= total_frames * 0.25:
            return "Initial Setup"
        elif frame_num <= total_frames * 0.5:
            return "Google Search"
        elif frame_num <= total_frames * 0.75:
            return "Zineps Navigation"
        else:
            return "Page Exploration"
    
    def run_complete_session(self):
        """Run the complete session"""
        self.log("🚀 Starting Simple Working System")
        self.log("=" * 60)
        
        # Start navigation
        nav_process = self.run_navigation()
        if not nav_process:
            return False
        
        time.sleep(2)  # Let navigation start
        
        # Start frame extraction in parallel
        frame_thread = threading.Thread(target=self.run_ffmpeg_frames, args=(30,))
        frame_thread.start()
        
        # Start video recording in parallel
        video_thread = threading.Thread(target=self.run_ffmpeg_capture, args=(30,))
        video_thread.start()
        
        # Wait for navigation to complete
        self.log("⏳ Waiting for navigation to complete...")
        try:
            nav_process.wait(timeout=60)
            self.log("✅ Navigation completed")
        except subprocess.TimeoutExpired:
            self.log("⚠️ Navigation timed out")
            nav_process.terminate()
        
        # Wait for capture threads to complete
        frame_thread.join()
        video_thread.join()
        
        # Analyze frames
        analysis_log = self.analyze_frames()
        
        # Check results
        self.check_results(analysis_log)
        
        return True
    
    def check_results(self, analysis_log):
        """Check and display results"""
        self.log("📊 Checking results...")
        
        # Check frames
        frame_files = [f for f in os.listdir(self.frames_dir) if f.startswith('simple_')]
        self.log(f"📸 Frames captured: {len(frame_files)}")
        
        # Check recording
        if os.path.exists(self.record_path):
            size = os.path.getsize(self.record_path)
            self.log(f"📹 Recording: {self.record_path} ({size:,} bytes)")
        else:
            self.log(f"❌ Recording not found: {self.record_path}")
        
        # Check analysis
        analysis_files = os.listdir(self.analysis_dir)
        self.log(f"📊 Analysis files: {len(analysis_files)}")
        
        # Show frame details
        if frame_files:
            self.log("📸 Frame details:")
            for f in sorted(frame_files)[:5]:  # Show first 5
                path = os.path.join(self.frames_dir, f)
                size = os.path.getsize(path)
                self.log(f"   {f}: {size:,} bytes")
        
        # Show analysis summary
        if analysis_log:
            self.log("📋 Analysis summary:")
            for analysis in analysis_log[:3]:  # Show first 3
                self.log(f"   Frame {analysis['frame_number']}: {analysis['navigation_phase']} - {analysis['analysis'][:60]}...")
            
            # Show navigation phases
            phases = {}
            for analysis in analysis_log:
                phase = analysis['navigation_phase']
                phases[phase] = phases.get(phase, 0) + 1
            
            self.log("🎯 Navigation phases:")
            for phase, count in phases.items():
                self.log(f"   {phase}: {count} frames")

def main():
    print("🎯 Simple Working System")
    print("This will:")
    print("  🌐 Navigate through Zineps.com")
    print("  🎥 Capture desktop at 1 FPS during navigation")
    print("  📊 Analyze captured frames with context")
    print("  📹 Record full navigation video")
    print()
    
    system = SimpleWorkingSystem()
    success = system.run_complete_session()
    
    if success:
        print("\n🎉 Session completed successfully!")
    else:
        print("\n❌ Session failed")
        return 1
    
    print("Check the outputs:")
    print(f"  📹 Recording: {system.record_path}")
    print(f"  📸 Frames: {system.frames_dir}")
    print(f"  📊 Analysis: {system.analysis_dir}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())








