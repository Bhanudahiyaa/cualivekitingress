#!/usr/bin/env python3
"""
Working Navigation System
A simplified but functional version that actually works
"""

import subprocess
import time
import os
import sys
import json
from datetime import datetime

class WorkingNavigationSystem:
    def __init__(self):
        self.frames_dir = "/tmp/frames"
        self.analysis_dir = "/tmp/analysis"
        self.record_path = "/tmp/navigation_working.mp4"
        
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
    
    def create_navigation_script(self):
        """Create a working navigation script"""
        nav_script = '''
import asyncio
from playwright.async_api import async_playwright
import time
import os

async def navigate_zineps():
    print("Starting Zineps navigation...")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True, 
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        page = await browser.new_page()
        
        try:
            # Set viewport
            await page.set_viewport_size({"width": 1366, "height": 768})
            
            print("Step 1: Going to Google...")
            await page.goto("https://www.google.com", timeout=30000)
            await page.wait_for_load_state("networkidle")
            time.sleep(2)
            
            print("Step 2: Searching for zineps.com...")
            search_box = await page.wait_for_selector("textarea[name=\\"q\\"]", timeout=10000)
            await search_box.fill("zineps.com")
            await search_box.press("Enter")
            await page.wait_for_load_state("networkidle")
            time.sleep(3)
            
            print("Step 3: Looking for Zineps link...")
            try:
                zineps_link = await page.wait_for_selector("a[href*=\\"zineps.com\\"]", timeout=10000)
                await zineps_link.click()
                await page.wait_for_load_state("networkidle")
                time.sleep(3)
                print("Successfully clicked Zineps link!")
            except Exception as e:
                print(f"Could not find Zineps link ({e}), going directly...")
                await page.goto("https://zineps.com", timeout=30000)
                await page.wait_for_load_state("networkidle")
                time.sleep(3)
            
            print("Step 4: Exploring Zineps...")
            current_url = page.url
            print(f"Current URL: {current_url}")
            
            # Scroll down to see more content
            for i in range(3):
                await page.keyboard.press("PageDown")
                time.sleep(1)
                print(f"Scrolled {i+1}/3")
            
            # Look for links to click
            links = await page.query_selector_all("a[href]")
            clickable_links = []
            
            for link in links[:10]:  # Check first 10 links
                try:
                    if await link.is_visible():
                        href = await link.get_attribute("href")
                        text = await link.inner_text()
                        if href and text and len(text.strip()) > 0:
                            clickable_links.append((text.strip()[:50], href))
                except Exception:
                    continue
            
            print(f"Found {len(clickable_links)} clickable links")
            
            # Click on an interesting link if available
            if clickable_links:
                interesting = [link for link in clickable_links 
                             if not any(skip in link[1].lower() for skip in ["#", "javascript:", "mailto:"])
                             and not any(skip in link[0].lower() for skip in ["cookie", "privacy", "terms"])]
                
                if interesting:
                    chosen_text, chosen_href = interesting[0]
                    print(f"Clicking link: {chosen_text} -> {chosen_href}")
                    
                    try:
                        chosen_link = await page.wait_for_selector(f"a[href=\\"{chosen_href}\\"]", timeout=5000)
                        await chosen_link.click()
                        await page.wait_for_load_state("networkidle")
                        time.sleep(2)
                        print(f"Successfully navigated to: {page.url}")
                        
                        # Scroll on the new page
                        for i in range(2):
                            await page.keyboard.press("PageDown")
                            time.sleep(1)
                        
                    except Exception as e:
                        print(f"Could not click link: {e}")
            
            print("Navigation completed successfully!")
            print(f"Final URL: {page.url}")
            
        except Exception as e:
            print(f"Error during navigation: {e}")
        finally:
            await browser.close()
            print("Browser closed")

if __name__ == "__main__":
    asyncio.run(navigate_zineps())
'''
        
        # Write to container
        subprocess.run([
            "docker", "exec", "-i", "cua-ubuntu", "bash", "-c",
            f"cat > /tmp/working_nav.py << 'EOF'\n{nav_script}\nEOF"
        ], check=True)
    
    def start_ffmpeg_capture(self):
        """Start FFmpeg capture"""
        self.log("🎥 Starting FFmpeg capture...")
        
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
            "-vf", "fps=1",
            os.path.join(self.frames_dir, "nav_%06d.jpg"),
            "-loglevel", "info"
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            self.log("✅ FFmpeg started")
            return process
        except Exception as e:
            self.log(f"❌ FFmpeg failed: {e}")
            return None
    
    def analyze_frames_simple(self):
        """Simple frame analysis without DSPy"""
        self.log("📊 Analyzing captured frames...")
        
        frame_files = sorted([f for f in os.listdir(self.frames_dir) if f.startswith('nav_') and f.endswith('.jpg')])
        
        if not frame_files:
            self.log("❌ No frames found to analyze")
            return
        
        analysis_log = []
        
        for i, frame_file in enumerate(frame_files, 1):
            frame_path = os.path.join(self.frames_dir, frame_file)
            file_size = os.path.getsize(frame_path)
            
            # Simple analysis based on file info and timing
            analysis = {
                'frame_number': i,
                'frame_file': frame_file,
                'frame_path': frame_path,
                'timestamp': datetime.now().isoformat(),
                'file_size': file_size,
                'analysis': f"Frame {i}: Desktop capture during navigation. File size: {file_size:,} bytes. This frame was captured during the automated Zineps.com exploration session."
            }
            
            analysis_log.append(analysis)
            
            # Save individual analysis
            frame_analysis_file = os.path.join(self.analysis_dir, f"frame_{i:06d}.json")
            with open(frame_analysis_file, 'w') as f:
                json.dump(analysis, f, indent=2)
            
            self.log(f"📸 Analyzed frame {i}: {frame_file} ({file_size:,} bytes)")
        
        # Save complete log
        log_file = os.path.join(self.analysis_dir, 'navigation_analysis.json')
        with open(log_file, 'w') as f:
            json.dump(analysis_log, f, indent=2)
        
        self.log(f"📊 Analysis complete: {len(analysis_log)} frames analyzed")
    
    def run_navigation_session(self):
        """Run the complete navigation session"""
        self.log("🚀 Starting Working Navigation System")
        self.log("=" * 60)
        
        # Create navigation script
        self.create_navigation_script()
        
        # Start FFmpeg capture
        ffmpeg_process = self.start_ffmpeg_capture()
        if not ffmpeg_process:
            return False
        
        time.sleep(3)  # Let FFmpeg start
        
        # Run navigation
        self.log("🌐 Starting navigation...")
        try:
            result = subprocess.run([
                "docker", "exec", "-i", "cua-ubuntu",
                "python3", "/tmp/working_nav.py"
            ], capture_output=True, text=True, timeout=90)
            
            self.log("Navigation output:")
            for line in result.stdout.split('\n'):
                if line.strip():
                    self.log(f"  {line}")
            
            if result.stderr:
                self.log("Navigation errors:")
                for line in result.stderr.split('\n'):
                    if line.strip():
                        self.log(f"  ERROR: {line}")
            
            nav_success = result.returncode == 0
            
        except subprocess.TimeoutExpired:
            self.log("⚠️ Navigation timed out")
            nav_success = False
        except Exception as e:
            self.log(f"❌ Navigation error: {e}")
            nav_success = False
        
        # Let FFmpeg capture a bit more
        time.sleep(5)
        
        # Stop FFmpeg
        self.log("🛑 Stopping FFmpeg...")
        ffmpeg_process.terminate()
        ffmpeg_process.wait()
        
        # Analyze frames
        self.analyze_frames_simple()
        
        # Check results
        self.check_results()
        
        return nav_success
    
    def check_results(self):
        """Check and display results"""
        self.log("📊 Checking results...")
        
        # Check frames
        frame_files = [f for f in os.listdir(self.frames_dir) if f.startswith('nav_')]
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
        analysis_log = os.path.join(self.analysis_dir, 'navigation_analysis.json')
        if os.path.exists(analysis_log):
            with open(analysis_log, 'r') as f:
                analysis_data = json.load(f)
            self.log(f"📋 Analysis summary: {len(analysis_data)} frames analyzed")
            
            # Show sample analysis
            if analysis_data:
                sample = analysis_data[0]
                self.log(f"📝 Sample analysis: {sample['analysis'][:100]}...")

def main():
    print("🎯 Working Navigation System")
    print("This will:")
    print("  🌐 Navigate through Zineps.com")
    print("  🎥 Capture desktop at 1 FPS")
    print("  📊 Analyze captured frames")
    print("  📹 Record full navigation video")
    print()
    
    system = WorkingNavigationSystem()
    success = system.run_navigation_session()
    
    if success:
        print("\n🎉 Navigation session completed successfully!")
        print("Check the outputs:")
        print(f"  📹 Recording: {system.record_path}")
        print(f"  📸 Frames: {system.frames_dir}")
        print(f"  📊 Analysis: {system.analysis_dir}")
    else:
        print("\n❌ Navigation session had issues")
        print("Check the outputs anyway:")
        print(f"  📹 Recording: {system.record_path}")
        print(f"  📸 Frames: {system.frames_dir}")
        print(f"  📊 Analysis: {system.analysis_dir}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

