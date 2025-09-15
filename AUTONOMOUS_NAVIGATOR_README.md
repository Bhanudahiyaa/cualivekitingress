# 🤖 Fully Autonomous Web Navigator

A production-grade autonomous web navigation system that uses Selenium for browser control, DSPy for AI reasoning, and FFmpeg for recording and streaming. Features adaptive exploration strategies, comprehensive logging, and automatic error recovery.

## 🎯 **Key Features**

### **🧠 Intelligent Navigation**

- **DSPy-powered decision making** - AI agents for planning, action selection, and replanning
- **Adaptive exploration strategies** - Automatically switches between breadth-first, depth-first, and targeted exploration
- **Error recovery** - Automatically replans when stuck or encountering failures
- **Captcha detection** - Identifies and skips captcha-protected pages

### **📹 Full Recording & Streaming**

- **Desktop recording** - Full MP4 recording at 30 FPS
- **Live streaming** - RTMP stream to LiveKit at 1 FPS
- **Screenshot capture** - One screenshot per navigation step
- **Comprehensive logging** - Every action, plan, and error logged

### **🔄 Production-Grade Autonomy**

- **Self-correcting** - Automatically adapts strategy when stuck
- **Configurable limits** - Max steps, failures, and timeouts
- **Graceful termination** - Clean exit conditions
- **Audit trail** - Complete replayable session with logs and video

## 🚀 **Quick Start**

### **1. Setup**

```bash
# Run setup script
./setup_autonomous.sh

# Or install manually
pip install -r autonomous_requirements.txt
```

### **2. Basic Usage**

```bash
# Navigate to Zineps.com with AI reasoning
python3 autonomous_navigator.py --target https://zineps.com --dspy-api-key YOUR_API_KEY

# Run in headless mode
python3 autonomous_navigator.py --target https://example.com --dspy-api-key YOUR_API_KEY --headless

# Custom limits
python3 autonomous_navigator.py --target https://zineps.com --max-steps 50 --max-failures 5 --dspy-api-key YOUR_API_KEY
```

### **3. Docker Usage**

```bash
# Run in Docker container
docker run -it --rm \
  -e DISPLAY=:1 \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  your-image python3 autonomous_navigator.py --target https://zineps.com --dspy-api-key YOUR_API_KEY
```

## 📋 **Command Line Options**

| Option           | Description                    | Default              |
| ---------------- | ------------------------------ | -------------------- |
| `--target`       | Target URL to navigate         | `https://zineps.com` |
| `--max-steps`    | Maximum navigation steps       | `100`                |
| `--max-failures` | Max failures before replanning | `10`                 |
| `--stream-key`   | RTMP stream key                | `autonomous_nav`     |
| `--dspy-api-key` | DSPy API key for AI reasoning  | Required             |
| `--headless`     | Run in headless mode           | `False`              |

## 🏗️ **Architecture**

### **Core Components**

#### **1. AutonomousNavigator**

- Main orchestrator class
- Manages Selenium WebDriver
- Coordinates all subsystems
- Handles error recovery and replanning

#### **2. DSPyAgents**

- **NavigationAgent** - Analyzes pages and suggests actions
- **Summarizer** - Generates page summaries
- **ReplanAgent** - Replans strategy when stuck

#### **3. Exploration Strategies**

- **Breadth-First** - Explore many links shallowly
- **Depth-First** - Follow one link chain deeply
- **Targeted** - Focus on specific elements (nav, footer)
- **Random** - Random exploration for variety

#### **4. Action System**

- **Click** - Click elements or coordinates
- **Scroll** - Scroll up/down or to position
- **Type** - Type text into form fields
- **Wait** - Pause for specified time
- **Navigate** - Go to specific URL
- **Hover** - Hover over elements

### **Data Flow**

```
1. Take Screenshot → 2. Extract DOM Elements → 3. DSPy Analysis → 4. Execute Action → 5. Log Results
                                    ↓
6. Check for Errors → 7. Replan if Needed → 8. Update Strategy → 9. Continue Navigation
```

## 📊 **Output Structure**

### **Generated Files**

```
navigation_logs/
├── actions.log              # JSON structured action log
├── errors.log               # Error details and screenshots
├── summaries.txt            # Page summaries from DSPy
├── plan.json                # Evolving exploration plan
└── screenshots/             # Screenshots per step
    ├── step_0001_20231201_120000.png
    ├── step_0002_20231201_120001.png
    └── ...
```

### **Recording Files**

- **`/tmp/autonomous_navigation_full.mp4`** - Full desktop recording (30 FPS)
- **`rtmp://127.0.0.1:1935/x/autonomous_nav`** - Live RTMP stream (1 FPS)

### **Log Formats**

#### **Actions Log (JSON)**

```json
{
  "step_number": 1,
  "timestamp": "2023-12-01T12:00:00",
  "action": {
    "type": "click",
    "target": "a[href*='zineps.com']",
    "value": null,
    "coordinates": null,
    "description": "Click on Zineps link"
  },
  "result": "Successfully clicked link",
  "strategy": "breadth_first",
  "screenshot_filename": "step_0001_20231201_120000.png",
  "page_url": "https://www.google.com/search?q=zineps.com",
  "page_title": "zineps.com - Google Search",
  "elements_found": 15,
  "success": true,
  "error_message": null
}
```

#### **Plan JSON**

```json
{
  "strategy": "breadth_first",
  "target_url": "https://zineps.com",
  "max_steps": 100,
  "max_failures": 10,
  "current_step": 25,
  "failures_count": 2,
  "visited_urls": ["https://www.google.com", "https://zineps.com"],
  "queued_links": ["https://zineps.com/about", "https://zineps.com/contact"],
  "strategy_switches": [
    {
      "from": "breadth_first",
      "to": "depth_first",
      "reason": "Too many shallow links, need deeper exploration",
      "timestamp": "2023-12-01T12:05:00"
    }
  ]
}
```

## 🔧 **Configuration**

### **Environment Variables**

```bash
export DSPY_API_KEY="your-openrouter-api-key"
export CHROME_HEADLESS="true"  # Optional
export MAX_STEPS="150"         # Optional
export MAX_FAILURES="15"       # Optional
```

### **Custom Strategies**

You can extend the exploration strategies by modifying the `_get_fallback_action()` method or implementing custom DSPy prompts.

### **Custom Actions**

Add new action types by extending the `ActionType` enum and implementing the logic in `execute_action()`.

## 🧪 **Testing**

### **Basic Test**

```bash
# Test with minimal steps
python3 autonomous_navigator.py --target https://example.com --max-steps 5 --dspy-api-key YOUR_API_KEY
```

### **Headless Test**

```bash
# Test in headless mode
python3 autonomous_navigator.py --target https://zineps.com --headless --dspy-api-key YOUR_API_KEY
```

### **Docker Test**

```bash
# Test in Docker
docker run -it --rm -e DISPLAY=:1 your-image python3 autonomous_navigator.py --target https://zineps.com --dspy-api-key YOUR_API_KEY
```

## 🐛 **Troubleshooting**

### **Common Issues**

#### **1. Chrome/ChromeDriver Issues**

```bash
# Check Chrome version
google-chrome --version

# Check ChromeDriver version
chromedriver --version

# Update ChromeDriver
pip install --upgrade webdriver-manager
```

#### **2. X11 Display Issues (Docker)**

```bash
# Start X11 server
Xvfb :1 -screen 0 1920x1080x24 &

# Set display
export DISPLAY=:1
```

#### **3. DSPy API Issues**

- Verify API key is correct
- Check OpenRouter account balance
- Ensure model is available

#### **4. FFmpeg Issues**

```bash
# Test FFmpeg
ffmpeg -f x11grab -i :1 -t 5 -y /tmp/test.mp4

# Check X11 access
xdpyinfo -display :1
```

### **Debug Mode**

```bash
# Enable debug logging
export PYTHONPATH=.
python3 -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from autonomous_navigator import AutonomousNavigator
navigator = AutonomousNavigator()
asyncio.run(navigator.run_autonomous_navigation())
"
```

## 📈 **Performance Tuning**

### **Memory Optimization**

- Reduce screenshot quality for large sites
- Limit DOM element extraction
- Use headless mode for better performance

### **Speed Optimization**

- Increase action delays for stability
- Use targeted exploration for specific goals
- Limit max steps for focused navigation

### **Accuracy Optimization**

- Improve DSPy prompts for better decisions
- Add more fallback logic
- Implement better error detection

## 🔒 **Security Considerations**

### **API Keys**

- Store DSPy API keys securely
- Use environment variables
- Rotate keys regularly

### **Browser Security**

- Run in isolated containers
- Disable unnecessary browser features
- Use headless mode in production

### **Data Privacy**

- Screenshots may contain sensitive data
- Logs may contain personal information
- Ensure compliance with data protection laws

## 🚀 **Production Deployment**

### **Docker Deployment**

```dockerfile
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    xvfb \
    wget \
    curl \
    unzip \
    google-chrome-stable \
    chromium-chromedriver

# Install Python dependencies
COPY autonomous_requirements.txt .
RUN pip install -r autonomous_requirements.txt

# Copy application
COPY autonomous_navigator.py .
COPY setup_autonomous.sh .

# Run setup
RUN chmod +x setup_autonomous.sh && ./setup_autonomous.sh

# Start X11 and run
CMD ["sh", "-c", "Xvfb :1 -screen 0 1920x1080x24 & export DISPLAY=:1 && python3 autonomous_navigator.py"]
```

### **Kubernetes Deployment**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: autonomous-navigator
spec:
  replicas: 1
  selector:
    matchLabels:
      app: autonomous-navigator
  template:
    metadata:
      labels:
        app: autonomous-navigator
    spec:
      containers:
        - name: navigator
          image: autonomous-navigator:latest
          env:
            - name: DISPLAY
              value: ":1"
            - name: DSPY_API_KEY
              valueFrom:
                secretKeyRef:
                  name: dspy-secret
                  key: api-key
          resources:
            requests:
              memory: "2Gi"
              cpu: "1000m"
            limits:
              memory: "4Gi"
              cpu: "2000m"
```

## 📚 **API Reference**

### **AutonomousNavigator Class**

#### **Methods**

- `__init__(target_url, max_steps, max_failures, stream_key, dspy_api_key, headless)`
- `run_autonomous_navigation()` - Main navigation loop
- `setup_selenium()` - Initialize WebDriver
- `start_recording()` - Start FFmpeg recording
- `stop_recording()` - Stop FFmpeg recording
- `take_screenshot(step_number)` - Capture screenshot
- `extract_dom_elements()` - Extract interactive elements
- `execute_action(action)` - Execute navigation action
- `replan_strategy(failure_reason)` - Replan when stuck

#### **Properties**

- `current_plan` - Current exploration plan
- `navigation_steps` - List of completed steps
- `log_dir` - Logging directory
- `screenshots_dir` - Screenshots directory

### **DSPyAgents Class**

#### **Methods**

- `analyze_page(screenshot_path, dom_elements, current_plan)` - Analyze page and suggest action
- `summarize_page(screenshot_path, page_url, page_title)` - Generate page summary
- `replan_strategy(current_plan, failure_reason, recent_actions)` - Replan strategy

## 🎉 **Success Criteria**

### **Navigation Success**

- ✅ Successfully navigates to target URL
- ✅ Explores multiple pages and sections
- ✅ Adapts strategy when stuck
- ✅ Recovers from errors automatically
- ✅ Generates comprehensive logs

### **Recording Success**

- ✅ Creates full MP4 recording
- ✅ Streams to RTMP endpoint
- ✅ Captures screenshots per step
- ✅ Logs all actions and errors

### **AI Success**

- ✅ Makes intelligent navigation decisions
- ✅ Summarizes pages accurately
- ✅ Replans strategy effectively
- ✅ Handles edge cases gracefully

---

**This autonomous navigator provides production-grade web exploration with full recording, comprehensive logging, and intelligent decision-making. It can adapt to different websites, recover from errors, and provide complete audit trails of navigation sessions.**







