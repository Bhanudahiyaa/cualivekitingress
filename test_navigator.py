#!/usr/bin/env python3
"""
Test script for QA Web Crawler
Tests the QA crawler without DSPy API key (fallback mode)
"""

import asyncio
import sys
import os
from autonomous_navigator import QACrawler

async def test_qa_crawler():
    """Test the QA crawler"""
    print("🤖 Starting QA Crawler Test")
    print("=" * 50)
    
    # Create QA crawler instance
    crawler = QACrawler(
        target_url="https://zineps.com",
        max_steps=20,  # Small test
        max_failures=5,
        max_depth=3,
        stream_key="test_qa_crawl",
        dspy_api_key=None,  # No API key - will use fallback
        headless=False  # Show browser for testing
    )
    
    try:
        # Run QA crawl
        await crawler.run_qa_crawl()
        
        print("\n✅ QA Crawler test completed successfully!")
        print(f"📁 Check logs in: {crawler.log_dir}")
        print(f"📸 Screenshots in: {crawler.screenshots_dir}")
        print(f"📊 Crawl graph: {crawler.log_dir}/crawl_graph.json")
        print(f"📋 QA report: {crawler.log_dir}/qa_report.txt")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    # Run the test
    success = asyncio.run(test_qa_crawler())
    sys.exit(0 if success else 1)
