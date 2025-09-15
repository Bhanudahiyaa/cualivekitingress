#!/usr/bin/env python3
"""
Simple CUA Web Crawler
Uses basic keyboard/mouse simulation without complex browser automation
"""

import time
import random
import logging
import subprocess
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SimpleCUAWebCrawler:
    """Simple web crawler using basic CUA capabilities"""
    
    def __init__(self):
        self.step_count = 0
        self.max_steps = 15
        
    def run_command(self, command, description):
        """Run a command and log the result"""
        try:
            self.step_count += 1
            logger.info(f"Step {self.step_count}: {description}")
            
            result = subprocess.run(command, check=True, capture_output=True, text=True)
            logger.info(f"✅ Step {self.step_count}: {description} - Success")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Step {self.step_count}: {description} - Failed: {e}")
            return False
    
    def open_browser_simple(self):
        """Open browser using simple method"""
        return self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "google-chrome", "--no-sandbox", "--disable-dev-shm-usage", 
            "--disable-gpu", "--disable-extensions", "--disable-plugins",
            "--disable-background-timer-throttling", "--disable-backgrounding-occluded-windows",
            "--disable-renderer-backgrounding", "--disable-features=TranslateUI",
            "--disable-ipc-flooding-protection", "--new-window", "about:blank"
        ], "Opening browser")
    
    def navigate_to_site(self):
        """Navigate to the website"""
        # Click address bar
        self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "key", "ctrl+l"
        ], "Clicking address bar")
        
        time.sleep(1)
        
        # Type URL
        self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "type", "https://zineps.com"
        ], "Typing URL")
        
        time.sleep(1)
        
        # Press Enter
        self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "key", "Return"
        ], "Navigating to site")
        
        time.sleep(5)  # Wait for page load
    
    def scroll_down(self):
        """Scroll down the page"""
        return self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "key", "Page_Down"
        ], "Scrolling down")
    
    def scroll_up(self):
        """Scroll up the page"""
        return self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "key", "Page_Up"
        ], "Scrolling up")
    
    def click_random(self):
        """Click at random coordinates"""
        x = random.randint(200, 1000)
        y = random.randint(200, 600)
        
        # Move mouse
        self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "mousemove", str(x), str(y)
        ], f"Moving mouse to ({x}, {y})")
        
        time.sleep(0.5)
        
        # Click
        self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "click", "1"
        ], f"Clicking at ({x}, {y})")
    
    def press_escape(self):
        """Press Escape key"""
        return self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "key", "Escape"
        ], "Pressing Escape")
    
    def go_back(self):
        """Go back in browser"""
        return self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "key", "alt+Left"
        ], "Going back")
    
    def refresh_page(self):
        """Refresh the page"""
        return self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "xdotool", "key", "ctrl+r"
        ], "Refreshing page")
    
    def take_screenshot(self):
        """Take a screenshot"""
        timestamp = int(time.time())
        screenshot_path = f"/tmp/screenshot_{timestamp}.png"
        
        return self.run_command([
            "docker", "exec", "-it", "--user", "root", "cua",
            "import", "-window", "root", screenshot_path
        ], f"Taking screenshot: {screenshot_path}")
    
    def human_browse(self):
        """Perform human-like browsing"""
        try:
            logger.info("🚀 Starting Simple CUA Web Crawling")
            
            # Step 1: Open browser
            if not self.open_browser_simple():
                logger.error("Failed to open browser")
                return False
            
            time.sleep(3)
            
            # Step 2: Navigate to site
            self.navigate_to_site()
            
            # Step 3: Handle any dialogs
            self.press_escape()
            time.sleep(2)
            
            # Define simple browsing actions
            actions = [
                ("scroll_down", "Scroll down to see content"),
                ("click_random", "Click on random element"),
                ("scroll_down", "Scroll down more"),
                ("click_random", "Click on another element"),
                ("scroll_down", "Scroll down"),
                ("click_random", "Click on a link"),
                ("go_back", "Go back to previous page"),
                ("scroll_down", "Scroll down"),
                ("click_random", "Click on a button"),
                ("scroll_down", "Scroll down"),
                ("click_random", "Click on another link"),
                ("scroll_down", "Scroll down"),
                ("click_random", "Click on an element"),
                ("go_back", "Go back"),
                ("scroll_down", "Final scroll")
            ]
            
            # Execute actions
            for i, (action, description) in enumerate(actions):
                if self.step_count >= self.max_steps:
                    logger.info(f"🏁 Reached maximum steps ({self.max_steps})")
                    break
                
                logger.info(f"--- Action {i+1}: {description} ---")
                
                if action == "scroll_down":
                    self.scroll_down()
                elif action == "scroll_up":
                    self.scroll_up()
                elif action == "click_random":
                    self.click_random()
                elif action == "go_back":
                    self.go_back()
                elif action == "refresh":
                    self.refresh_page()
                elif action == "screenshot":
                    self.take_screenshot()
                elif action == "escape":
                    self.press_escape()
                
                # Random pause between actions
                time.sleep(random.uniform(2, 4))
            
            logger.info(f"✅ Browsing completed! Performed {self.step_count} steps")
            return True
            
        except Exception as e:
            logger.error(f"Browsing failed: {e}")
            return False

def main():
    """Main function"""
    logger.info("🚀 Starting Simple CUA Web Crawler")
    
    # Install required tools
    logger.info("🔧 Installing required tools...")
    try:
        subprocess.run([
            "docker", "exec", "-it", "--user", "root", "cua",
            "apt-get", "update", "-qq"
        ], check=True)
        
        subprocess.run([
            "docker", "exec", "-it", "--user", "root", "cua",
            "apt-get", "install", "-y", "-qq", "xdotool", "imagemagick"
        ], check=True)
        
        logger.info("✅ Tools installed successfully")
    except Exception as e:
        logger.error(f"Failed to install tools: {e}")
        return
    
    # Start crawling
    crawler = SimpleCUAWebCrawler()
    crawler.human_browse()

if __name__ == "__main__":
    main()
