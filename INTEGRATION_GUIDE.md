# 🔗 Integration Guide: LiveKit CUA System with Existing Navigator & Planning Agent

## 🎯 **Integration Strategy**

Instead of building from scratch, integrate the LiveKit execution layer with your existing:

- **Planning Agent** - Generates navigation plans and strategies
- **Robust Navigator** - Handles complex navigation logic
- **Decision Engine** - Makes real-time navigation decisions

## 🏗️ **Integration Architecture**

```
Your Existing System:
├── Planning Agent (generates plans)
├── Robust Navigator (executes plans)
└── Decision Engine (makes decisions)

+ LiveKit Execution Layer:
├── MasterNavigationSystem (orchestrates execution)
├── FFmpeg Capture (records & streams)
├── Playwright Automation (browser control)
└── DSPy Analysis (frame analysis)
```

## 🔧 **Core Integration Points**

### **1. Replace Playwright Script with Your Navigator**

Instead of the hardcoded Playwright script, use your existing navigator:

```python
# In master_navigation_system.py
def start_navigation(self):
    """Start your existing navigator instead of hardcoded script"""
    self.log("🌐 Starting your robust navigator...")

    try:
        # Import your existing navigator
        from your_existing_codebase import RobustNavigator, PlanningAgent

        # Create your navigator instance
        self.navigator = RobustNavigator()
        self.planning_agent = PlanningAgent()

        # Start navigation with your existing logic
        self.navigation_process = subprocess.Popen([
            "docker", "exec", "-i", "cua-ubuntu",
            "python3", "/tmp/your_navigator_script.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

        self.log("✅ Your navigator started successfully")
        return True
    except Exception as e:
        self.log(f"❌ Failed to start your navigator: {e}")
        return False
```

### **2. Create Integration Script for Container**

Create a script that runs your navigator in the container:

```python
# your_navigator_integration.py
import asyncio
import sys
import os
sys.path.append('/path/to/your/existing/codebase')

from your_existing_codebase import RobustNavigator, PlanningAgent
from your_existing_codebase import DecisionEngine

class LiveKitNavigatorIntegration:
    def __init__(self):
        self.navigator = RobustNavigator()
        self.planning_agent = PlanningAgent()
        self.decision_engine = DecisionEngine()

    async def execute_navigation_plan(self, target_url="https://zineps.com"):
        """Execute navigation using your existing planning and navigation logic"""

        # Generate plan using your planning agent
        plan = await self.planning_agent.generate_navigation_plan(target_url)
        print(f"📋 Generated plan: {plan}")

        # Execute plan using your robust navigator
        result = await self.navigator.execute_plan(plan)
        print(f"✅ Navigation result: {result}")

        return result

async def main():
    integration = LiveKitNavigatorIntegration()
    await integration.execute_navigation_plan()

if __name__ == "__main__":
    asyncio.run(main())
```

### **3. Enhanced Master Navigation System**

Modify the master system to work with your existing components:

```python
class MasterNavigationSystem:
    def __init__(self, your_navigator=None, your_planning_agent=None):
        # ... existing initialization ...

        # Your existing components
        self.your_navigator = your_navigator
        self.your_planning_agent = your_planning_agent

    def create_navigation_script(self):
        """Create script that uses your existing navigator"""
        nav_script = '''
import asyncio
import sys
import os

# Add your existing codebase to path
sys.path.append('/path/to/your/existing/codebase')

from your_existing_codebase import RobustNavigator, PlanningAgent

async def navigate_with_your_system():
    print("Starting your robust navigator...")

    # Initialize your components
    navigator = RobustNavigator()
    planning_agent = PlanningAgent()

    # Generate navigation plan
    plan = await planning_agent.generate_navigation_plan("https://zineps.com")
    print(f"Generated plan: {plan}")

    # Execute with your navigator
    result = await navigator.execute_plan(plan)
    print(f"Navigation completed: {result}")

if __name__ == "__main__":
    asyncio.run(navigate_with_your_system())
'''

        # Write to container
        subprocess.run([
            "docker", "exec", "-i", "cua-ubuntu", "bash", "-c",
            f"cat > /tmp/your_navigator_script.py << 'EOF'\n{nav_script}\nEOF"
        ], check=True)

    def start_navigation(self):
        """Start your existing navigator"""
        self.log("🌐 Starting your robust navigator...")

        # Create the integration script
        self.create_navigation_script()

        try:
            self.navigation_process = subprocess.Popen([
                "docker", "exec", "-i", "cua-ubuntu",
                "python3", "/tmp/your_navigator_script.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

            self.log("✅ Your navigator started successfully")
            return True
        except Exception as e:
            self.log(f"❌ Failed to start your navigator: {e}")
            return False
```

## 📦 **Files to Copy/Import**

### **1. Core LiveKit Components (Copy these)**

```
cua-livekit/
├── master_navigation_system.py     # Main orchestrator
├── livekit_manager.py              # LiveKit API management
├── stream_processor.py             # Video stream processing
├── livekit_cli.py                  # CLI interface
├── dspy_worker.py                  # AI frame analysis
├── requirements.txt                # Dependencies
└── docker-compose.yml              # Container setup
```

### **2. Configuration Files (Copy these)**

```
cua-livekit/
├── livekit-server-config-resolved.yaml
├── ingress-config-resolved.yaml
└── scripts/
    ├── up_cua.sh
    └── common.sh
```

### **3. Integration Scripts (Create these)**

```
your_existing_codebase/
├── livekit_integration.py          # Main integration class
├── navigator_adapter.py            # Adapter for your navigator
└── livekit_executor.py             # Execution layer
```

## 🔄 **Integration Workflow**

### **1. Setup Phase**

```python
# In your existing codebase
from livekit_integration import LiveKitExecutor

class YourExistingSystem:
    def __init__(self):
        self.planning_agent = PlanningAgent()
        self.navigator = RobustNavigator()
        self.livekit_executor = LiveKitExecutor()

    async def execute_with_livekit(self, target_url):
        # Generate plan with your existing logic
        plan = await self.planning_agent.generate_plan(target_url)

        # Execute with LiveKit recording and streaming
        result = await self.livekit_executor.execute_plan(plan)

        return result
```

### **2. Execution Phase**

```python
# Your existing execution flow
async def main():
    system = YourExistingSystem()

    # Your existing planning logic
    target = "https://zineps.com"
    plan = await system.planning_agent.generate_plan(target)

    # Execute with LiveKit integration
    result = await system.livekit_executor.execute_plan(plan)

    # Your existing result processing
    await system.process_result(result)
```

## 🎯 **Key Integration Points**

### **1. Plan Execution**

```python
class LiveKitExecutor:
    def __init__(self):
        self.master_system = MasterNavigationSystem()

    async def execute_plan(self, plan):
        """Execute your existing plan with LiveKit recording"""

        # Start LiveKit system
        await self.master_system.start_ffmpeg_capture()
        await self.master_system.start_dspy_analysis()

        # Execute your plan
        result = await self.execute_your_plan(plan)

        # Stop LiveKit system
        await self.master_system.stop_all_processes()

        return result
```

### **2. Real-time Analysis Integration**

```python
class EnhancedNavigator:
    def __init__(self, your_navigator):
        self.navigator = your_navigator
        self.frame_analyzer = DSPyFrameAnalyzer()

    async def navigate_with_analysis(self, plan):
        """Navigate with real-time frame analysis"""

        for step in plan.steps:
            # Execute step with your navigator
            result = await self.navigator.execute_step(step)

            # Analyze current frame
            analysis = await self.frame_analyzer.analyze_current_frame()

            # Use analysis to inform next steps
            if analysis.suggests_alternative:
                step = self.adapt_step(step, analysis)

        return result
```

### **3. Decision Engine Integration**

```python
class LiveKitDecisionEngine:
    def __init__(self, your_decision_engine):
        self.decision_engine = your_decision_engine
        self.frame_analyzer = DSPyFrameAnalyzer()

    async def make_decision(self, context, current_frame):
        """Make decisions using your existing logic + frame analysis"""

        # Analyze current frame
        frame_analysis = await self.frame_analyzer.analyze(current_frame)

        # Combine with your existing decision logic
        decision = await self.decision_engine.make_decision(
            context=context,
            frame_analysis=frame_analysis
        )

        return decision
```

## 🚀 **Quick Start Integration**

### **1. Copy Core Files**

```bash
# Copy LiveKit components to your codebase
cp -r cua-livekit/livekit_* your_existing_codebase/
cp -r cua-livekit/docker-compose.yml your_existing_codebase/
cp -r cua-livekit/*.yaml your_existing_codebase/
```

### **2. Install Dependencies**

```bash
# Add to your requirements.txt
cat cua-livekit/requirements.txt >> your_existing_codebase/requirements.txt
pip install -r your_existing_codebase/requirements.txt
```

### **3. Create Integration Class**

```python
# your_existing_codebase/livekit_integration.py
from master_navigation_system import MasterNavigationSystem
from your_existing_codebase import RobustNavigator, PlanningAgent

class LiveKitIntegration:
    def __init__(self):
        self.master_system = MasterNavigationSystem()
        self.navigator = RobustNavigator()
        self.planning_agent = PlanningAgent()

    async def execute_with_recording(self, target_url):
        """Execute your existing navigation with LiveKit recording"""

        # Start LiveKit system
        self.master_system.start_ffmpeg_capture()
        self.master_system.start_dspy_analysis()

        # Use your existing planning and navigation
        plan = await self.planning_agent.generate_plan(target_url)
        result = await self.navigator.execute_plan(plan)

        # Stop LiveKit system
        self.master_system.stop_all_processes()

        return result
```

### **4. Use in Your Existing Code**

```python
# In your existing main file
from livekit_integration import LiveKitIntegration

async def main():
    # Your existing setup
    system = YourExistingSystem()

    # Add LiveKit integration
    livekit = LiveKitIntegration()

    # Execute with recording
    result = await livekit.execute_with_recording("https://zineps.com")

    # Your existing result processing
    await system.process_result(result)
```

## 🎉 **Benefits of This Integration**

✅ **Keep Your Existing Logic** - No need to rewrite your planning agent or navigator  
✅ **Add Recording & Streaming** - Get video recording and LiveKit streaming for free  
✅ **Real-time Analysis** - DSPy frame analysis to inform your decisions  
✅ **Production Ready** - All the monitoring, error handling, and cleanup is already done  
✅ **Easy to Extend** - Modular design makes it easy to add more features

This approach lets you leverage all your existing intelligence while adding the execution and recording capabilities of the LiveKit system!







