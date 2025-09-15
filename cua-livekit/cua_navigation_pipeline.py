import os
import subprocess
import time
import glob
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

# ----------------------------
# Config
# ----------------------------
LIVEKIT_RTMP_URL = "rtmp://127.0.0.1:1935/x"
STREAM_KEY = "Q2vosRqSEMha"   # Stream key from LiveKit ingress
LOCAL_RECORDING = "/tmp/session.mp4"
FRAME_DIR = "frames"

# ----------------------------
# Step 1: Start ffmpeg (stream + record)
# ----------------------------
ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-framerate", "1",        # 1 FPS
    "-f", "x11grab",
    "-i", ":1",               # CUA desktop display
    "-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency",
    "-b:v", "800k", "-maxrate", "800k", "-bufsize", "1600k",
    "-f", "flv", f"{LIVEKIT_RTMP_URL}/{STREAM_KEY}",
    "-c:v", "libx264", "-preset", "veryfast", "-r", "30", LOCAL_RECORDING
]

ffmpeg_proc = subprocess.Popen(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

time.sleep(5)  # give ffmpeg time to warm up

# ----------------------------
# Step 2: Automated navigation with Selenium
# ----------------------------
options = webdriver.ChromeOptions()
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)

try:
    # Google
    driver.get("https://www.google.com")
    time.sleep(3)

    search_box = driver.find_element(By.NAME, "q")
    search_box.send_keys("zineps.com")
    search_box.send_keys(Keys.RETURN)
    time.sleep(3)

    link = driver.find_element(By.PARTIAL_LINK_TEXT, "zineps.com")
    link.click()
    time.sleep(5)

    # Scroll and explore
    for _ in range(3):
        driver.find_element(By.TAG_NAME, "body").send_keys(Keys.PAGE_DOWN)
        time.sleep(2)

    links = driver.find_elements(By.TAG_NAME, "a")
    if links:
        links[0].click()
        time.sleep(5)
        driver.find_element(By.TAG_NAME, "body").send_keys(Keys.PAGE_DOWN)

    time.sleep(10)

finally:
    driver.quit()

# ----------------------------
# Step 3: Stop ffmpeg
# ----------------------------
ffmpeg_proc.terminate()
ffmpeg_proc.wait()

# ----------------------------
# Step 4: Extract frames
# ----------------------------
os.makedirs(FRAME_DIR, exist_ok=True)
subprocess.run([
    "ffmpeg", "-i", LOCAL_RECORDING,
    "-vf", "fps=1",
    os.path.join(FRAME_DIR, "frame_%04d.png")
])

# ----------------------------
# Step 5: Analyze frames with dspy
# ----------------------------
# NOTE: Replace with real dspy API calls
def dspy_analyze(img_path):
    # Placeholder: pretend dspy returns summary
    return f"Analyzed {os.path.basename(img_path)} (fake summary)"

frames = sorted(glob.glob(os.path.join(FRAME_DIR, "*.png")))
with open("session_summary.txt", "w") as f:
    for frame in frames:
        summary = dspy_analyze(frame)
        print(f"{frame}: {summary}")
        f.write(f"{frame}: {summary}\n")

print("\n✅ Pipeline complete!\n")
print(f"Recording saved at: {LOCAL_RECORDING}")
print(f"Frames in: {FRAME_DIR}/")
print("Session summaries written to: session_summary.txt")
