"""
Quick test to verify aggregators are configured correctly
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aggregators.config import config
from aggregators.twitter_crawler.crawler import TwitterCrawler


def test_configuration():
    """Test that all configurations are set"""
    print("=" * 60)
    print("Testing Twitter Aggregator Configuration")
    print("=" * 60)
    
    # Test Twitter
    print("\n🐦 Twitter/X Crawler:")
    if config.TWITTER_BEARER_TOKEN:
        print(f"   ✅ Bearer Token configured (length: {len(config.TWITTER_BEARER_TOKEN)})")
        
        # Try to create crawler instance
        try:
            crawler = TwitterCrawler()
            print("   ✅ Crawler class loads successfully")
        except Exception as e:
            print(f"   ❌ Error creating crawler: {e}")
    else:
        print("   ❌ Bearer Token not set")
    
    # Test Backend URL
    print("\n🔗 Backend Configuration:")
    print(f"   Backend URL: {config.GROUPBUY_API_BASE}")
    
    # Test Keywords
    print(f"\n📝 Keywords: {len(config.BUYING_INTENT_KEYWORDS)} configured")
    print(f"   Sample: {', '.join(config.BUYING_INTENT_KEYWORDS[:3])}...")
    
    # Test Hashtags
    print(f"\n#️⃣  Hashtags: {len(config.TWITTER_HASHTAGS)} configured")
    print(f"   {', '.join(config.TWITTER_HASHTAGS)}")
    
    print("\n" + "=" * 60)
    print("✅ Configuration test complete!")
    print("=" * 60)
    
    print("\n📋 Next Steps:")
    print("1. Start backend: cd .. && uvicorn app.main:app --reload")
    print("2. Run Twitter crawler: python main.py")


if __name__ == "__main__":
    test_configuration()

