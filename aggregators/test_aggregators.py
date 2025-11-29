"""
Test aggregators without requiring Discord/Reddit credentials
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aggregators.shared.groupbuy_client import GroupBuyClient, extract_product_name, find_matching_deal_sync
from aggregators.config import config


async def test_product_detection():
    """Test product name extraction"""
    print("\n" + "=" * 60)
    print("Testing Product Detection")
    print("=" * 60)
    
    test_messages = [
        "I'm looking to buy an iPhone 15",
        "Anyone doing a group buy for Adobe Creative Cloud?",
        "Want to buy a Macbook, any bulk discounts?",
        "Looking for group purchase on gaming headset",
        "Interested in buying a new laptop"
    ]
    
    print("\nTesting keyword detection and product extraction:")
    for msg in test_messages:
        product = extract_product_name(msg)
        print(f"\n  Message: {msg[:50]}...")
        print(f"  Detected Product: {product or 'None'}")
    
    print("\n✅ Product detection test complete!")


async def test_deal_matching():
    """Test deal matching"""
    print("\n" + "=" * 60)
    print("Testing Deal Matching")
    print("=" * 60)
    
    async with GroupBuyClient() as client:
        all_deals = await client.get_all_deals()
        
        if not all_deals:
            print("\n⚠️  No deals found. Create some deals first!")
            return
        
        print(f"\nFound {len(all_deals)} active deals:")
        for deal in all_deals:
            discount = (
                (deal.get('original_price', 0) - deal.get('discounted_price', 0)) / 
                max(deal.get('original_price', 1), 1) * 100
            )
            print(f"  - {deal.get('product_name')}: {discount:.0f}% OFF")
        
        # Test matching
        print("\n\nTesting product matching:")
        test_products = ["Macbook", "iPhone", "Adobe", "Gaming"]
        
        for product in test_products:
            matches = await client.search_deals(product)
            if matches:
                best = matches[0]
                discount = (
                    (best.get('original_price', 0) - best.get('discounted_price', 0)) / 
                    max(best.get('original_price', 1), 1) * 100
                )
                print(f"\n  '{product}' → Found: {best.get('product_name')} ({discount:.0f}% OFF)")
            else:
                print(f"\n  '{product}' → No matches")
    
    print("\n✅ Deal matching test complete!")


async def test_intent_creation():
    """Test intent creation"""
    print("\n" + "=" * 60)
    print("Testing Intent Creation")
    print("=" * 60)
    
    async with GroupBuyClient() as client:
        deals = await client.get_all_deals()
        
        if not deals:
            print("\n⚠️  No deals to test with")
            return
        
        # Test creating intent
        test_deal = deals[0]
        test_address = "test:social_media_user_123"
        
        print(f"\nCreating intent for deal: {test_deal.get('product_name')}")
        print(f"User address: {test_address}")
        
        intent = await client.create_intent(
            deal_id=test_deal.get('id'),
            user_address=test_address,
            source="test",
            source_metadata={"test": True}
        )
        
        if intent:
            print(f"✅ Intent created successfully!")
            print(f"   Intent ID: {intent.get('id')}")
            print(f"   Status: {intent.get('status')}")
        else:
            print("❌ Failed to create intent")
    
    print("\n✅ Intent creation test complete!")


async def simulate_discord_flow():
    """Simulate Discord bot flow"""
    print("\n" + "=" * 60)
    print("Simulating Discord Bot Flow")
    print("=" * 60)
    
    async with GroupBuyClient() as client:
        # Simulate user message
        user_message = "I'm looking to buy a Macbook"
        print(f"\n👤 User: {user_message}")
        
        # Extract product
        product = extract_product_name(user_message)
        if not product:
            # Fallback: use keywords from message
            words = user_message.split()
            # Find capitalized words or common product terms
            product = ' '.join([w for w in words if w[0].isupper() or w.lower() in ['macbook', 'iphone', 'laptop', 'headset']][:3])
        
        print(f"🔍 Detected product: {product}")
        
        # Find deals
        deals = await client.search_deals(product) if product else []
        
        if deals:
            best_deal = max(
                deals,
                key=lambda d: (
                    (d.get('original_price', 0) - d.get('discounted_price', 0)) / 
                    max(d.get('original_price', 1), 1)
                )
            )
            
            discount = (
                (best_deal.get('original_price', 0) - best_deal.get('discounted_price', 0)) / 
                max(best_deal.get('original_price', 1), 1) * 100
            )
            
            print(f"\n🤖 Bot Response:")
            print(f"   🛒 GroupBuy Deal Found!")
            print(f"   Product: {best_deal.get('product_name')}")
            print(f"   Discount: {discount:.0f}% OFF")
            print(f"   Price: ${best_deal.get('discounted_price', 0):.2f}")
            print(f"   Progress: {best_deal.get('current_count', 0)}/{best_deal.get('threshold', 0)} people")
            print(f"   Link: http://localhost:8000/dashboard?deal={best_deal.get('id')}")
        else:
            print(f"\n🤖 Bot: No deals found for '{product}'")
    
    print("\n✅ Discord flow simulation complete!")


async def simulate_twitter_flow():
    """Simulate Twitter crawler flow"""
    print("\n" + "=" * 60)
    print("Simulating Twitter/X Crawler Flow")
    print("=" * 60)
    
    async with GroupBuyClient() as client:
        all_deals = await client.get_all_deals()
        
        # Simulate Twitter tweet
        tweet_text = "Looking for group buy on iPhone 15. Anyone interested? #GroupBuy"
        
        print(f"\n🐦 Twitter Tweet:")
        print(f"   {tweet_text}")
        
        # Check for buying intent
        text = tweet_text.lower()
        has_intent = any(keyword in text for keyword in config.BUYING_INTENT_KEYWORDS)
        
        if has_intent:
            print(f"   ✅ Buying intent detected!")
            
            # Extract product
            product = extract_product_name(tweet_text)
            if not product:
                # Fallback
                words = tweet_text.split()
                product = ' '.join([w for w in words if w[0].isupper() or 'iphone' in w.lower()][:3])
            print(f"   🔍 Product: {product}")
            
            # Find matching deal
            if product:
                matching_deal = find_matching_deal_sync(product, all_deals)
                
                if matching_deal:
                    discount = (
                        (matching_deal.get('original_price', 0) - matching_deal.get('discounted_price', 0)) / 
                        max(matching_deal.get('original_price', 1), 1) * 100
                    )
                    
                    print(f"\n💬 Bot Reply:")
                    print(f"   🛒 GroupBuy Deal Found!")
                    print(f"   Product: {matching_deal.get('product_name')}")
                    print(f"   Discount: {discount:.0f}% OFF")
                    print(f"   Price: ${matching_deal.get('discounted_price', 0):.2f}")
                    print(f"   Progress: {matching_deal.get('current_count', 0)}/{matching_deal.get('threshold', 0)} people")
                    print(f"   Join: http://localhost:8000/dashboard?deal={matching_deal.get('id')}")
                else:
                    print(f"   ⚠️  No matching deals found")
            else:
                print(f"   ⚠️  Could not extract product name")
        else:
            print(f"   ❌ No buying intent detected")
    
    print("\n✅ Twitter flow simulation complete!")


async def main():
    """Run all tests"""
    print("=" * 60)
    print("GroupBuy Aggregators - Comprehensive Test")
    print("=" * 60)
    
    # Test 1: Product Detection
    await test_product_detection()
    
    # Test 2: Deal Matching
    await test_deal_matching()
    
    # Test 3: Intent Creation
    await test_intent_creation()
    
    # Test 4: Discord Flow
    await simulate_discord_flow()
    
    # Test 5: Twitter Flow
    await simulate_twitter_flow()
    
    print("\n" + "=" * 60)
    print("✅ All Tests Complete!")
    print("=" * 60)
    print("\nNext Steps:")
    print("1. Get Discord/Reddit credentials (see SETUP.md)")
    print("2. Add credentials to .env file")
    print("3. Run: python -m aggregators.main --discord")
    print("4. Run: python -m aggregators.main --reddit")


if __name__ == "__main__":
    asyncio.run(main())

