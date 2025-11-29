"""
Demo script to show how Twitter crawler matches tweets to deals
"""

import asyncio
import sys
sys.path.insert(0, '.')
from aggregators.shared.groupbuy_client import GroupBuyClient, extract_product_name, find_matching_deal_sync


async def test_scan():
    print("=" * 60)
    print("        TWITTER CRAWLER DEMO")
    print("=" * 60)
    print()
    
    # Check active deals
    client = GroupBuyClient()
    async with client:
        deals = await client.get_all_deals()
        print(f"📦 Found {len(deals)} active deals:")
        print("-" * 40)
        for deal in deals:
            discount = ((deal['original_price'] - deal['discounted_price']) / deal['original_price']) * 100
            print(f"  • {deal['product_name']}: {discount:.0f}% OFF (${deal['discounted_price']})")
        print()
    
    # Simulate tweet detection
    print("=" * 60)
    print("        SIMULATING TWEET DETECTION")
    print("=" * 60)
    print()
    
    test_tweets = [
        "Anyone buying iPhone 15? Looking for a group deal!",
        "Want to buy PlayStation 5 but its too expensive. Any bulk discounts?",
        "Looking for Adobe Creative Cloud subscription deals #GroupBuy",
        "Just random tweet about weather today",
        "group buy macbook pro anyone interested?"
    ]
    
    for i, tweet in enumerate(test_tweets, 1):
        print(f"Tweet #{i}:")
        print(f'  "{tweet}"')
        print()
        
        product = extract_product_name(tweet)
        print(f"  🔍 Detected product: {product if product else 'None'}")
        
        if product and deals:
            match = find_matching_deal_sync(product, deals)
            if match:
                discount = ((match['original_price'] - match['discounted_price']) / match['original_price']) * 100
                print(f"  ✅ MATCHED DEAL: {match['product_name']}")
                print(f"     Price: ${match['discounted_price']} (was ${match['original_price']})")
                print(f"     Discount: {discount:.0f}% OFF")
                print(f"     Progress: {match.get('current_count', 0)}/{match['threshold']} people")
                print()
                print(f"  📨 Would reply:")
                print(f"     '🛒 Found a GroupBuy for {product}! {discount:.0f}% off - join now!'")
            else:
                print(f"  ❌ No matching deal found")
        else:
            print(f"  ⏭️  Skipped (no product detected)")
        
        print()
        print("-" * 40)
        print()


if __name__ == "__main__":
    asyncio.run(test_scan())

