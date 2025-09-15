#!/usr/bin/env python3
"""
LiveKit Integration Package
Complete integration layer for existing navigator and planning agent systems
"""

import asyncio
import subprocess
import time
import os
import sys
import json
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass

# LiveKit components (these need to be copied to your codebase)
try:
    from master_navigation_system import MasterNavigationSystem
    from livekit_manager import LiveKitManager, LiveKitConfig
    from stream_processor import StreamProcessor, ProcessingConfig
    from dspy_worker import analyze_frame
except ImportError:
    print("⚠️ LiveKit components not found. Please copy the LiveKit files to your codebase first.")
    print("Required files: master_navigation_system.py, livekit_manager.py, stream_processor.py, dspy_worker.py")

@dataclass
class NavigationPlan:
    """Navigation plan structure"""
    target_url: str
    steps: List[Dict[str, Any]]
    estimated_duration: int
    metadata: Dict[str, Any]

@dataclass
class NavigationResult:
    """Navigation result structure"""
    success: bool
    final_url: str
    steps_completed: int
    total_steps: int
    duration: float
    errors: List[str]
    metadata: Dict[str, Any]

class LiveKitNavigatorIntegration:
    """
    Integration class that connects your existing navigator with LiveKit execution
    """
    
    def __init__(self, 
                 your_navigator=None, 
                 your_planning_agent=None,
                 your_decision_engine=None,
                 enable_recording=True,
                 enable_streaming=False,
                 enable_analysis=True):
        """
        Initialize the integration
        
        Args:
            your_navigator: Your existing navigator instance
            your_planning_agent: Your existing planning agent instance
            your_decision_engine: Your existing decision engine instance
            enable_recording: Whether to record video
            enable_streaming: Whether to stream to LiveKit
            enable_analysis: Whether to analyze frames with AI
        """
        self.your_navigator = your_navigator
        self.your_planning_agent = your_planning_agent
        self.your_decision_engine = your_decision_engine
        
        self.enable_recording = enable_recording
        self.enable_streaming = enable_streaming
        self.enable_analysis = enable_analysis
        
        # LiveKit components
        self.master_system = None
        self.livekit_manager = None
        self.stream_processor = None
        
        # State
        self.is_recording = False
        self.is_streaming = False
        self.current_plan = None
        self.current_result = None
        
    def log(self, message):
        """Log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
    
    async def initialize_livekit(self):
        """Initialize LiveKit components"""
        try:
            self.log("🔧 Initializing LiveKit components...")
            
            # Initialize master navigation system
            self.master_system = MasterNavigationSystem()
            
            # Initialize LiveKit manager
            livekit_config = LiveKitConfig(
                ws_url="ws://127.0.0.1:7880",
                api_key="devkey",
                api_secret="secret"
            )
            self.livekit_manager = LiveKitManager(livekit_config)
            
            # Initialize stream processor if analysis is enabled
            if self.enable_analysis:
                processing_config = ProcessingConfig(
                    save_frames=True,
                    frame_save_interval=30,
                    display_window=False,
                    ai_processing=True,
                    analytics_enabled=True
                )
                self.stream_processor = StreamProcessor(processing_config, livekit_config)
            
            self.log("✅ LiveKit components initialized")
            return True
            
        except Exception as e:
            self.log(f"❌ Failed to initialize LiveKit: {e}")
            return False
    
    async def start_recording(self):
        """Start video recording and analysis"""
        if not self.enable_recording:
            return True
            
        try:
            self.log("🎥 Starting video recording...")
            
            # Start FFmpeg capture
            if self.master_system:
                success = self.master_system.start_ffmpeg_capture()
                if success:
                    self.is_recording = True
                    self.log("✅ Video recording started")
                    return True
            
            self.log("❌ Failed to start video recording")
            return False
            
        except Exception as e:
            self.log(f"❌ Error starting recording: {e}")
            return False
    
    async def start_analysis(self):
        """Start AI frame analysis"""
        if not self.enable_analysis:
            return True
            
        try:
            self.log("🤖 Starting AI analysis...")
            
            if self.master_system:
                success = self.master_system.start_dspy_analysis()
                if success:
                    self.log("✅ AI analysis started")
                    return True
            
            self.log("❌ Failed to start AI analysis")
            return False
            
        except Exception as e:
            self.log(f"❌ Error starting analysis: {e}")
            return False
    
    async def stop_recording(self):
        """Stop video recording and analysis"""
        try:
            self.log("🛑 Stopping recording and analysis...")
            
            if self.master_system:
                self.master_system.stop_all_processes()
                self.is_recording = False
                self.log("✅ Recording stopped")
            
            return True
            
        except Exception as e:
            self.log(f"❌ Error stopping recording: {e}")
            return False
    
    async def execute_plan_with_recording(self, plan: NavigationPlan) -> NavigationResult:
        """
        Execute your existing navigation plan with LiveKit recording
        
        Args:
            plan: Your existing navigation plan
            
        Returns:
            NavigationResult: Result of the navigation execution
        """
        start_time = time.time()
        self.current_plan = plan
        
        try:
            self.log(f"🚀 Starting navigation plan: {plan.target_url}")
            
            # Start recording if enabled
            if self.enable_recording:
                await self.start_recording()
                await self.start_analysis()
            
            # Execute your existing navigation logic
            if self.your_navigator and hasattr(self.your_navigator, 'execute_plan'):
                # Use your existing navigator
                result = await self.your_navigator.execute_plan(plan)
            else:
                # Fallback to basic navigation
                result = await self._fallback_navigation(plan)
            
            # Create navigation result
            duration = time.time() - start_time
            navigation_result = NavigationResult(
                success=result.get('success', True),
                final_url=result.get('final_url', plan.target_url),
                steps_completed=result.get('steps_completed', len(plan.steps)),
                total_steps=len(plan.steps),
                duration=duration,
                errors=result.get('errors', []),
                metadata=result.get('metadata', {})
            )
            
            self.current_result = navigation_result
            self.log(f"✅ Navigation completed in {duration:.2f}s")
            
            return navigation_result
            
        except Exception as e:
            self.log(f"❌ Navigation failed: {e}")
            return NavigationResult(
                success=False,
                final_url=plan.target_url,
                steps_completed=0,
                total_steps=len(plan.steps),
                duration=time.time() - start_time,
                errors=[str(e)],
                metadata={}
            )
        finally:
            # Stop recording
            if self.enable_recording:
                await self.stop_recording()
    
    async def _fallback_navigation(self, plan: NavigationPlan) -> Dict[str, Any]:
        """Fallback navigation if your navigator is not available"""
        self.log("⚠️ Using fallback navigation (your navigator not available)")
        
        # Basic navigation using Playwright
        nav_script = f'''
import asyncio
from playwright.async_api import async_playwright

async def navigate():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--no-sandbox"])
        page = await browser.new_page()
        
        try:
            await page.goto("{plan.target_url}")
            await page.wait_for_load_state("networkidle")
            
            # Basic exploration
            for i in range(3):
                await page.keyboard.press("PageDown")
                await asyncio.sleep(1)
            
            return {{
                "success": True,
                "final_url": page.url,
                "steps_completed": 3,
                "errors": []
            }}
        finally:
            await browser.close()

asyncio.run(navigate())
'''
        
        # Write and execute script
        subprocess.run([
            "docker", "exec", "-i", "cua-ubuntu", "bash", "-c",
            f"cat > /tmp/fallback_nav.py << 'EOF'\n{nav_script}\nEOF"
        ], check=True)
        
        result = subprocess.run([
            "docker", "exec", "-i", "cua-ubuntu",
            "python3", "/tmp/fallback_nav.py"
        ], capture_output=True, text=True)
        
        return {
            "success": result.returncode == 0,
            "final_url": plan.target_url,
            "steps_completed": 3,
            "errors": [result.stderr] if result.stderr else []
        }
    
    async def execute_with_your_planner(self, target_url: str) -> NavigationResult:
        """
        Execute navigation using your existing planning agent and navigator
        
        Args:
            target_url: Target URL to navigate to
            
        Returns:
            NavigationResult: Result of the navigation execution
        """
        try:
            # Generate plan using your planning agent
            if self.your_planning_agent and hasattr(self.your_planning_agent, 'generate_plan'):
                plan = await self.your_planning_agent.generate_plan(target_url)
            else:
                # Fallback plan
                plan = NavigationPlan(
                    target_url=target_url,
                    steps=[{"action": "navigate", "url": target_url}],
                    estimated_duration=120,
                    metadata={}
                )
            
            # Execute plan with recording
            result = await self.execute_plan_with_recording(plan)
            
            return result
            
        except Exception as e:
            self.log(f"❌ Failed to execute with planner: {e}")
            return NavigationResult(
                success=False,
                final_url=target_url,
                steps_completed=0,
                total_steps=0,
                duration=0,
                errors=[str(e)],
                metadata={}
            )
    
    def get_recording_info(self) -> Dict[str, Any]:
        """Get information about the current recording"""
        if not self.master_system:
            return {"error": "Master system not initialized"}
        
        try:
            # Check recording file
            result = subprocess.run([
                "docker", "exec", "cua-ubuntu", "test", "-f", "/tmp/navigation_session.mp4"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                # Get file size
                size_result = subprocess.run([
                    "docker", "exec", "cua-ubuntu", "stat", "-c", "%s", "/tmp/navigation_session.mp4"
                ], capture_output=True, text=True)
                size = int(size_result.stdout.strip()) if size_result.returncode == 0 else 0
                
                return {
                    "recording_file": "/tmp/navigation_session.mp4",
                    "file_size": size,
                    "is_recording": self.is_recording
                }
            else:
                return {"error": "Recording file not found"}
                
        except Exception as e:
            return {"error": str(e)}
    
    def get_analysis_info(self) -> Dict[str, Any]:
        """Get information about the current analysis"""
        if not self.master_system:
            return {"error": "Master system not initialized"}
        
        try:
            # Check frames directory
            result = subprocess.run([
                "docker", "exec", "cua-ubuntu", "ls", "/tmp/frames"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                frame_files = [f for f in result.stdout.split('\n') if f.endswith('.jpg')]
                
                # Check analysis directory
                analysis_result = subprocess.run([
                    "docker", "exec", "cua-ubuntu", "ls", "/tmp/analysis"
                ], capture_output=True, text=True)
                
                analysis_files = []
                if analysis_result.returncode == 0:
                    analysis_files = [f for f in analysis_result.stdout.split('\n') if f.strip()]
                
                return {
                    "frames_captured": len(frame_files),
                    "analysis_files": len(analysis_files),
                    "frames_directory": "/tmp/frames",
                    "analysis_directory": "/tmp/analysis"
                }
            else:
                return {"error": "Frames directory not found"}
                
        except Exception as e:
            return {"error": str(e)}

# Example usage and integration
class ExampleIntegration:
    """Example of how to integrate with your existing system"""
    
    def __init__(self):
        # Your existing components
        self.planning_agent = None  # Your existing planning agent
        self.navigator = None       # Your existing navigator
        self.decision_engine = None # Your existing decision engine
        
        # LiveKit integration
        self.livekit = LiveKitNavigatorIntegration(
            your_navigator=self.navigator,
            your_planning_agent=self.planning_agent,
            your_decision_engine=self.decision_engine,
            enable_recording=True,
            enable_streaming=False,
            enable_analysis=True
        )
    
    async def run_navigation_with_recording(self, target_url: str):
        """Run navigation with LiveKit recording"""
        
        # Initialize LiveKit
        await self.livekit.initialize_livekit()
        
        # Execute navigation
        result = await self.livekit.execute_with_your_planner(target_url)
        
        # Get recording info
        recording_info = self.livekit.get_recording_info()
        analysis_info = self.livekit.get_analysis_info()
        
        print(f"Navigation result: {result}")
        print(f"Recording info: {recording_info}")
        print(f"Analysis info: {analysis_info}")
        
        return result

# Usage example
async def main():
    """Example usage"""
    integration = ExampleIntegration()
    
    # Run navigation with recording
    result = await integration.run_navigation_with_recording("https://zineps.com")
    
    print(f"Navigation completed: {result.success}")
    print(f"Duration: {result.duration:.2f}s")
    print(f"Final URL: {result.final_url}")

if __name__ == "__main__":
    asyncio.run(main())







