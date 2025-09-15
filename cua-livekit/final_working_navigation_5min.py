import asyncio
from playwright.async_api import async_playwright
import os
import subprocess
import time
import signal
import sys
import threading

# Global variable to track if we should stop
should_stop = False
ffmpeg_proc = None

def signal_handler(signum, frame):
    global should_stop
    print(f"\n⏰ Timeout reached! Stopping navigation...")
    should_stop = True

def stop_ffmpeg_gracefully():
    """Stop FFmpeg gracefully after a delay to allow proper file finalization"""
    global ffmpeg_proc
    if ffmpeg_proc:
        print("🛑 Stopping FFmpeg gracefully...")
        # Send SIGTERM to allow FFmpeg to finalize the file
        ffmpeg_proc.terminate()
        # Wait for FFmpeg to finish writing
        try:
            ffmpeg_proc.wait(timeout=10)
            print("✅ FFmpeg stopped gracefully")
        except subprocess.TimeoutExpired:
            print("⚠️ FFmpeg taking too long, forcing stop...")
            ffmpeg_proc.kill()
            ffmpeg_proc.wait()

async def final_navigation():
    global should_stop, ffmpeg_proc
    
    # Generate unique timestamp for this session
    timestamp = int(time.time())
    video_filename = f"/tmp/navigation_session_{timestamp}.mp4"
    screenshot_filename = f"/tmp/final_page_{timestamp}.png"
    
    print("🚀 Starting Final Working Navigation (5-minute auto-termination)")
    print(f"📹 Recording to: {video_filename}")
    print("=" * 60)
    
    # Set up 5-minute timeout
    signal.signal(signal.SIGALRM, signal_handler)
    signal.alarm(300)  # 5 minutes = 300 seconds
    
    # Set display
    os.environ["DISPLAY"] = ":1"
    
    # Start FFmpeg in background
    print("🎥 Starting FFmpeg capture...")
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "x11grab",
        "-framerate", "1",
        "-i", ":1",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-r", "30",
        video_filename,
        "-loglevel", "info"
    ]
    
    ffmpeg_proc = subprocess.Popen(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(3)
    print("✅ FFmpeg started")
    
    # Set up auto-termination timer
    def auto_terminate():
        time.sleep(300)  # Wait 5 minutes
        if not should_stop:
            print("\n⏰ 5-minute auto-termination triggered!")
            should_stop = True
            stop_ffmpeg_gracefully()
    
    # Start auto-termination in background thread
    termination_thread = threading.Thread(target=auto_terminate, daemon=True)
    termination_thread.start()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--start-maximized"]
        )
        page = await browser.new_page()
        
        try:
            if should_stop:
                return
                
            print("Step 1: Going to Google...")
            await page.goto("https://www.google.com", timeout=30000)
            await page.wait_for_load_state("networkidle")
            print("✅ Google loaded")
            time.sleep(2)
            
            if should_stop:
                return
                
            print("Step 2: Searching for zineps.com...")
            search_box = await page.wait_for_selector("textarea[name=\"q\"]", timeout=10000)
            await search_box.fill("zineps.com")
            time.sleep(1)
            await search_box.press("Enter")
            await page.wait_for_load_state("networkidle")
            print("✅ Search completed")
            time.sleep(2)
            
            if should_stop:
                return
                
            print("Step 3: Looking for Zineps link...")
            try:
                zineps_link = await page.wait_for_selector("a[href*=\"zineps.com\"]", timeout=10000)
                print("✅ Found Zineps link, clicking...")
                await zineps_link.click()
                await page.wait_for_load_state("networkidle", timeout=15000)
                print("✅ Successfully navigated to Zineps!")
                time.sleep(2)
            except:
                print("Step 3b: Going directly to Zineps...")
                try:
                    await page.goto("https://zineps.com", timeout=15000)
                    await page.wait_for_load_state("networkidle", timeout=15000)
                    print("✅ Direct navigation to Zineps!")
                    time.sleep(2)
                except Exception as e:
                    print(f"⚠️ Zineps navigation failed: {e}")
                    print("Continuing with current page...")
            
            if should_stop:
                return
                
            print("Step 4: Exploring current page...")
            current_url = page.url
            print(f"Current URL: {current_url}")
            
            # Scroll and explore (reduced time)
            for i in range(3):
                if should_stop:
                    break
                print(f"  Scrolling {i+1}/3...")
                await page.keyboard.press("PageDown")
                time.sleep(1)
            
            if should_stop:
                return
                
            print("Step 5: Looking for clickable links...")
            links = await page.query_selector_all("a[href]")
            clickable_links = []
            
            for link in links[:5]:  # Reduced from 10 to 5
                if should_stop:
                    break
                try:
                    if await link.is_visible():
                        href = await link.get_attribute("href")
                        text = await link.inner_text()
                        if href and text and len(text.strip()) > 0:
                            clickable_links.append((text.strip()[:30], href))
                except:
                    continue
            
            print(f"Found {len(clickable_links)} clickable links")
            
            if clickable_links and not should_stop:
                # Click on first interesting link
                interesting = [link for link in clickable_links 
                             if not any(skip in link[1].lower() for skip in ["#", "javascript:", "mailto:"])
                             and not any(skip in link[0].lower() for skip in ["cookie", "privacy", "terms", "login", "sign"])]
                
                if interesting:
                    chosen_text, chosen_href = interesting[0]
                    print(f"Clicking link: {chosen_text} -> {chosen_href}")
                    
                    try:
                        chosen_link = await page.wait_for_selector(f"a[href=\"{chosen_href}\"]", timeout=3000)
                        await chosen_link.click()
                        await page.wait_for_load_state("networkidle", timeout=10000)
                        print(f"✅ Successfully navigated to: {page.url}")
                        time.sleep(2)
                    except Exception as e:
                        print(f"⚠️ Could not click link: {e}")
            
            if should_stop:
                return
                
            print("Step 6: Final exploration...")
            for i in range(2):  # Reduced from 3 to 2
                if should_stop:
                    break
                await page.keyboard.press("PageDown")
                time.sleep(1)
            
            if should_stop:
                return
                
            print("Step 7: Taking final screenshot...")
            await page.screenshot(path=screenshot_filename)
            print(f"✅ Screenshot saved to {screenshot_filename}")
            
            print("✅ Navigation completed successfully!")
            
        except Exception as e:
            print(f"❌ Error: {e}")
        finally:
            print("Closing browser...")
            await browser.close()
    
    # Stop FFmpeg gracefully
    stop_ffmpeg_gracefully()
    
    # Cancel the alarm
    signal.alarm(0)
    
    # Wait a moment for file to be finalized
    time.sleep(2)
    
    # Check results
    if os.path.exists(video_filename):
        size = os.path.getsize(video_filename)
        print(f"✅ Recording saved: {video_filename} ({size:,} bytes)")
        print(f"📁 Copy command: docker cp cua-ubuntu:{video_filename} ./")
        
        # Test if video is valid
        try:
            result = subprocess.run(['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_format', video_filename], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✅ Video file is valid and playable!")
            else:
                print("❌ Video file appears to be corrupted")
        except:
            print("⚠️ Could not verify video file")
    else:
        print("❌ No recording found")

if __name__ == "__main__":
    asyncio.run(final_navigation())
