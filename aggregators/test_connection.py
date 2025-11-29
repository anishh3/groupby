"""
Quick test script to verify aggregator setup
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aggregators.shared.groupbuy_client import GroupBuyClient
from aggregators.config import config


async def test_backend():
    """Test backend connection"""
    print("=" * 60)
    print("Testing GroupBuy Backend Connection")
    print("=" * 60)
    
    async with GroupBuyClient() as client:
        # Test health
        print("\n1. Testing health check...")
        is_healthy = await client.health_check()
        if is_healthy:
            print("   ✅ Backend is healthy!")
        else:
            print("   ❌ Backend is not reachable!")
            print(f"   URL: {config.GROUPBUY_API_BASE}")
            return False
        
        # Test get deals
        print("\n2. Testing get all deals...")
        deals = await client.get_all_deals()
        print(f"   Found {len(deals)} active deals")
        
        if deals:
            print("\n   Sample deals:")
            for deal in deals[:3]:
                discount = (
                    (deal.get('original_price', 0) - deal.get('discounted_price', 0)) / 
                    max(deal.get('original_price', 1), 1) * 100
                )
                print(f"   - {deal.get('product_name')}: {discount:.0f}% OFF")
        
        # Test search
        print("\n3. Testing deal search...")
        if deals:
            product = deals[0].get('product_name', '')
            matches = await client.search_deals(product)
            print(f"   Search for '{product}': {len(matches)} matches")
            if matches:
                print("   ✅ Search working!")
        else:
            print("   ⚠️  No deals to test search with")
        
        print("\n" + "=" * 60)
        print("✅ Backend connection test complete!")
        print("=" * 60)
        return True


def test_config():
    """Test configuration"""
    print("\n" + "=" * 60)
    print("Testing Configuration")
    print("=" * 60)
    
    print(f"\nBackend URL: {config.GROUPBUY_API_BASE}")
    
    print(f"\nTwitter/X Crawler:")
    if config.TWITTER_BEARER_TOKEN:
        print(f"   ✅ Bearer Token configured (length: {len(config.TWITTER_BEARER_TOKEN)})")
    else:
        print("   ❌ Bearer Token not set (set TWITTER_BEARER_TOKEN in .env)")
    
    print(f"\nKeywords: {len(config.BUYING_INTENT_KEYWORDS)} configured")
    print(f"Hashtags: {len(config.TWITTER_HASHTAGS)} configured")
    
    print("\n" + "=" * 60)


async def main():
    """Run all tests"""
    test_config()
    success = await test_backend()
    
    if success:
        print("\n✅ All tests passed! You're ready to run aggregators.")
        print("\nNext steps:")
        print("  - Discord: python -m aggregators.main --discord")
        print("  - Twitter: python -m aggregators.main --twitter")
        print("  - Both:    python -m aggregators.main --all")
    else:
        print("\n❌ Some tests failed. Please fix issues above.")


if __name__ == "__main__":
    asyncio.run(main())

