"""
Test script to verify aggregators can start
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aggregators.config import config
from aggregators.twitter_crawler.crawler import TwitterCrawler

print("=" * 60)
print("Testing Twitter Aggregator Initialization")
print("=" * 60)

# Test Twitter Crawler
print("\n🐦 Testing Twitter/X Crawler...")
try:
    crawler = TwitterCrawler()
    print("   ✅ Twitter crawler initialized successfully!")
    print(f"   ✅ Bearer Token configured: {len(config.TWITTER_BEARER_TOKEN)} chars")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 60)
print("✅ All tests complete!")
print("=" * 60)

print("\n📋 To run Twitter aggregator:")
print("   python main.py")
print("\n⚠️  Note: Backend must be running for full functionality")
print("   Start backend: cd .. && uvicorn app.main:app --reload")

