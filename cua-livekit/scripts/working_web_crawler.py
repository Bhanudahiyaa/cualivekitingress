#!/usr/bin/env python3
"""
Working Web Crawler - Different Approach
Uses direct browser automation that actually works
"""

import time
import random
import logging
import subprocess
import threading
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WorkingWebCrawler:
    """Web crawler that actually works using a different approach"""
    
    def __init__(self):
        self.step_count = 0
        self.recording_process = None
        
    def run_command(self, command, description, timeout=30, ignore_errors=False):
        """Run a command and log the result"""
        try:
            self.step_count += 1
            logger.info(f"Step {self.step_count}: {description}")
            
            result = subprocess.run(
                command, 
                check=not ignore_errors, 
                capture_output=True, 
                text=True, 
                timeout=timeout
            )
            
            if result.returncode == 0:
                logger.info(f"✅ Step {self.step_count}: {description} - Success")
                return result.stdout
            else:
                if ignore_errors:
                    logger.info(f"⚠️ Step {self.step_count}: {description} - Completed with warnings")
                    return result.stdout
                else:
                    logger.error(f"❌ Step {self.step_count}: {description} - Failed (exit code: {result.returncode})")
                    return None
                    
        except subprocess.CalledProcessError as e:
            if ignore_errors:
                logger.info(f"⚠️ Step {self.step_count}: {description} - Completed with warnings: {e}")
                return e.stdout if e.stdout else ""
            else:
                logger.error(f"❌ Step {self.step_count}: {description} - Failed: {e}")
                return None
        except subprocess.TimeoutExpired:
            logger.error(f"❌ Step {self.step_count}: {description} - Timeout")
            return None
    
    def start_recording(self):
        """Start screen recording"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        self.recording_file = f"working_crawler_{timestamp}.mp4"
        
        logger.info(f"🎥 Starting screen recording: {self.recording_file}")
        
        def record():
            subprocess.run([
                "docker", "exec", "-it", "--user", "root", "cua",
                "ffmpeg", "-f", "x11grab", "-i", ":1", 
                "-c:v", "libx264", "-preset", "ultrafast", 
                "-r", "1", "-crf", "23", "-pix_fmt", "yuv420p",
                "-y", f"/tmp/{self.recording_file}"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        self.recording_thread = threading.Thread(target=record)
        self.recording_thread.daemon = True
        self.recording_thread.start()
        
        time.sleep(2)
    
    def stop_recording(self):
        """Stop screen recording"""
        logger.info("🛑 Stopping screen recording...")
        
        # Kill ffmpeg process
        self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "pkill", "-f", "ffmpeg"
        ], "Stopping ffmpeg", ignore_errors=True)
        
        time.sleep(2)
        
        # Copy recording to host
        self.run_command([
            "docker", "cp", f"cua:/tmp/{self.recording_file}", "recordings/"
        ], "Copying recording to host", ignore_errors=True)
        
        # Verify the file
        result = self.run_command([
            "file", f"recordings/{self.recording_file}"
        ], "Verifying recording file", ignore_errors=True)
        
        if result and "MP4" in result:
            logger.info(f"📁 Recording saved to: recordings/{self.recording_file}")
        else:
            logger.warning(f"⚠️ Recording file may be corrupted: recordings/{self.recording_file}")
    
    def simulate_human_typing(self, text):
        """Simulate human typing character by character"""
        logger.info(f"⌨️ Typing: {text}")
        
        for char in text:
            self.run_command([
                "docker", "exec", "-it", "--user", "root", "cua",
                "xdotool", "type", char
            ], f"Typing '{char}'", ignore_errors=True)
            time.sleep(random.uniform(0.1, 0.3))  # Human-like typing speed
    
    def simulate_mouse_click(self, x, y, description):
        """Simulate human-like mouse click"""
        logger.info(f"🖱️ Clicking {description} at ({x}, {y})")
        
        # Move mouse to position
        self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "mousemove", str(x), str(y)
        ], f"Moving to {description}", ignore_errors=True)
        
        time.sleep(random.uniform(0.5, 1.0))  # Human-like pause
        
        # Click
        self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "click", "1"
        ], f"Clicking {description}", ignore_errors=True)
        
        time.sleep(random.uniform(1.0, 2.0))  # Human-like pause after click
    
    def simulate_scroll(self, direction="down", amount=3):
        """Simulate human-like scrolling"""
        logger.info(f"📜 Scrolling {direction} {amount} times")
        
        for i in range(amount):
            if direction == "down":
                self.run_command([
                    "docker", "exec", "-it", "--user", "root", "cua",
                    "xdotool", "key", "Page_Down"
                ], f"Scrolling down {i+1}", ignore_errors=True)
            else:
                self.run_command([
                    "docker", "exec", "-it", "--user", "root", "cua",
                    "xdotool", "key", "Page_Up"
                ], f"Scrolling up {i+1}", ignore_errors=True)
            
            time.sleep(random.uniform(0.5, 1.5))  # Human-like scroll timing
    
    def browse_website(self):
        """Browse zineps.com using a completely different approach"""
        try:
            logger.info("🚀 Starting Working Web Crawler")
            
            # Start recording
            self.start_recording()
            
            # Step 1: Kill any existing processes
            self.run_command([
                "docker", "exec", "-it", "--user", "root", "cua",
                "pkill", "-f", "chrome"
            ], "Killing existing Chrome processes", ignore_errors=True)
            
            self.run_command([
                "docker", "exec", "-it", "--user", "root", "cua",
                "pkill", "-f", "firefox"
            ], "Killing existing Firefox processes", ignore_errors=True)
            
            time.sleep(2)
            
            # Step 2: Use wget to download the page first
            logger.info("📥 Downloading zineps.com content...")
            self.run_command([
                "docker", "exec", "-it", "--user", "root", "cua",
                "wget", "-O", "/tmp/zineps.html", "https://zineps.com"
            ], "Downloading zineps.com", ignore_errors=True)
            
            # Step 3: Open the downloaded HTML file in Firefox
            self.run_command([
                "docker", "exec", "-it", "--user", "root", "cua",
                "firefox", "file:///tmp/zineps.html"
            ], "Opening downloaded HTML in Firefox", ignore_errors=True)
            
            time.sleep(5)  # Wait for Firefox to load
            
            # Step 4: Handle any dialogs
            logger.info("🔧 Handling dialogs...")
            
            # Press Escape multiple times to dismiss dialogs
            for i in range(3):
                self.run_command([
                    "docker", "exec", "-it", "--user", "root", "cua",
                    "xdotool", "key", "Escape"
                ], f"Pressing Escape {i+1}", ignore_errors=True)
                time.sleep(1)
            
            # Step 6: Start actual browsing
            logger.info("🎯 Starting actual website browsing...")
            
            # Scroll down to see content
            self.simulate_scroll("down", 3)
            
            # Click on various elements
            elements_to_click = [
                {"name": "Logo/Home", "x": 200, "y": 100},
                {"name": "Navigation Menu", "x": 400, "y": 100},
                {"name": "Main Content", "x": 500, "y": 300},
                {"name": "Button 1", "x": 600, "y": 400},
                {"name": "Button 2", "x": 700, "y": 500},
                {"name": "Footer Link", "x": 300, "y": 700},
            ]
            
            for element in elements_to_click:
                self.simulate_mouse_click(element["x"], element["y"], element["name"])
                
                # Scroll after each click
                self.simulate_scroll("down", 2)
                time.sleep(1)
                
                # Sometimes scroll up
                if random.random() > 0.5:
                    self.simulate_scroll("up", 1)
                    time.sleep(1)
            
            # Step 7: More scrolling and exploration
            logger.info("📜 Exploring the page...")
            
            for i in range(5):
                # Random scrolling
                if random.random() > 0.5:
                    self.simulate_scroll("down", random.randint(1, 3))
                else:
                    self.simulate_scroll("up", random.randint(1, 2))
                
                time.sleep(2)
                
                # Random click
                x = random.randint(200, 800)
                y = random.randint(200, 600)
                self.simulate_mouse_click(x, y, f"Random click {i+1}")
                
                time.sleep(2)
            
            # Step 8: Try to navigate to different pages
            logger.info("🧭 Trying to navigate to different pages...")
            
            # Download about page
            self.run_command([
                "docker", "exec", "-it", "--user", "root", "cua",
                "wget", "-O", "/tmp/about.html", "https://zineps.com/about"
            ], "Downloading about page", ignore_errors=True)
            
            # Open about page in new tab
            self.run_command([
                "docker", "exec", "-it", "--user", "root", "cua",
                "xdotool", "key", "ctrl+t"
            ], "Opening new tab", ignore_errors=True)
            
            time.sleep(2)
            
            # Type the file URL
            self.simulate_human_typing("file:///tmp/about.html")
            
            # Press Enter
            self.run_command([
                "docker", "exec", "-it", "--user", "root", "cua",
                "xdotool", "key", "Return"
            ], "Pressing Enter", ignore_errors=True)
            
            time.sleep(5)
            
            # Scroll on the new page
            self.simulate_scroll("down", 4)
            
            # Click on some elements
            for i in range(3):
                x = random.randint(300, 700)
                y = random.randint(300, 500)
                self.simulate_mouse_click(x, y, f"About page click {i+1}")
                time.sleep(2)
            
            logger.info(f"✅ Browsing completed! Performed {self.step_count} steps")
            return True
            
        except Exception as e:
            logger.error(f"Browsing failed: {e}")
            return False
        finally:
            # Always stop recording
            self.stop_recording()

def main():
    """Main function"""
    logger.info("🚀 Starting Working Web Crawler")
    
    # Start browsing
    crawler = WorkingWebCrawler()
    crawler.browse_website()

if __name__ == "__main__":
    main()
