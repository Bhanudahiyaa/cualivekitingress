#!/usr/bin/env python3
"""
Test script for Comprehensive QA Automation System
"""

import asyncio
import sys
import os
from autonomous_navigator import HumanBehaviorQATester

async def test_comprehensive_qa():
    """Test the comprehensive QA automation system"""
    print("🤖 Starting Comprehensive QA Test")
    print("=" * 50)

    # Create tester instance
    tester = HumanBehaviorQATester(
        target_url="https://zineps.com",
        max_steps=5,  # Small test
        max_depth=2,
        max_failures=3,
        stream_key="comprehensive_qa_test",
        dspy_api_key=os.getenv("OPENROUTER_API_KEY"),  # Use environment variable
        headless=False  # Show browser for testing
    )

    try:
        # Run comprehensive QA test
        await tester.run_qa_crawl()

        print("\n✅ Comprehensive QA test completed successfully!")
        print(f"📁 Check logs in: {tester.log_dir}")
        print(f"📸 Screenshots in: {tester.screenshots_dir}")
        print(f"📊 Crawl graph: {tester.log_dir}/crawl_graph.json")
        print(f"📋 QA report: {tester.log_dir}/qa_report.txt")

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if tester.driver:
            tester.driver.quit()

if __name__ == "__main__":
    # Set a dummy API key if not set for local testing without DSPy
    if "OPENROUTER_API_KEY" not in os.environ:
        os.environ["OPENROUTER_API_KEY"] = "sk-dummy-key"
        print("Warning: OPENROUTER_API_KEY not set, using dummy key. DSPy agents may not function.")

    asyncio.run(test_comprehensive_qa())







