#!/usr/bin/env python3
"""
Test script for Human-Behavior QA Automation System
Tests the human behavior QA tester with realistic interactions
"""

import asyncio
import sys
import os
from autonomous_navigator import HumanBehaviorQATester

async def test_human_qa():
    """Test the human behavior QA tester"""
    print("🤖 Starting Human-Behavior QA Test")
    print("=" * 60)
    
    # Create QA tester instance
    tester = HumanBehaviorQATester(
        target_url="https://zineps.com",
        max_steps=30,  # Small test
        max_failures=10,
        max_depth=3,
        stream_key="test_human_qa",
        dspy_api_key=None,  # No API key - will use fallback
        headless=False,  # Show browser for testing
        config_file="config.yaml"
    )
    
    try:
        # Run human behavior QA test
        await tester.run_human_qa_test()
        
        print("\n✅ Human-Behavior QA test completed successfully!")
        print(f"📁 Check logs in: {tester.log_dir}")
        print(f"📸 Screenshots in: {tester.screenshots_dir}")
        print(f"📊 Crawl graph: {tester.log_dir}/crawl_graph.json")
        print(f"📋 QA report: {tester.log_dir}/qa_report.txt")
        print(f"📝 Actions log: {tester.log_dir}/actions.log")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    # Run the test
    success = asyncio.run(test_human_qa())
    sys.exit(0 if success else 1)







