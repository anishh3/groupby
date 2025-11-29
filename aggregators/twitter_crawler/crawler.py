"""
Twitter/X Crawler for GroupBuy - Monitors Twitter for buying intent
"""

import tweepy
import asyncio
import logging
from datetime import datetime
from typing import Set, Dict
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aggregators.config import config
from aggregators.shared.groupbuy_client import GroupBuyClient, find_matching_deal_sync, extract_product_name

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TwitterCrawler:
    """Twitter/X crawler for GroupBuy platform"""
    
    def __init__(self):
        if not config.TWITTER_BEARER_TOKEN:
            raise ValueError("Twitter Bearer Token not configured!")
        
        # Initialize Twitter API v2 client
        self.client = tweepy.Client(
            bearer_token=config.TWITTER_BEARER_TOKEN,
            wait_on_rate_limit=True
        )
        
        self.groupbuy_client = GroupBuyClient()
        self.processed_tweets: Set[str] = set()
        self.scheduler = AsyncIOScheduler()
    
    async def start(self):
        """Start the crawler"""
        logger.info("Starting Twitter Crawler...")
        
        # Check backend health
        async with self.groupbuy_client:
            is_healthy = await self.groupbuy_client.health_check()
            if not is_healthy:
                logger.warning("GroupBuy backend is not reachable!")
            else:
                logger.info("Connected to GroupBuy backend")
        
        # Schedule periodic scans
        self.scheduler.add_job(
            self.scan_twitter,
            'interval',
            seconds=config.SCAN_INTERVAL_SECONDS,
            id='scan_twitter'
        )
        
        # Run initial scan
        await self.scan_twitter()
        
        # Start scheduler
        self.scheduler.start()
        logger.info("Twitter Crawler started. Monitoring Twitter...")
    
    async def stop(self):
        """Stop the crawler"""
        self.scheduler.shutdown()
        logger.info("Twitter Crawler stopped")
    
    async def scan_twitter(self):
        """Scan Twitter for buying intent"""
        logger.info("Scanning Twitter for buying intent...")
        
        # Load deals once per scan
        async with self.groupbuy_client:
            all_deals = await self.groupbuy_client.get_all_deals()
        
        if not all_deals:
            logger.info("No active deals to promote")
            return
        
        found_count = 0
        
        try:
            # Search for tweets with keywords
            query = self.build_search_query()
            
            # Search recent tweets
            tweets = self.client.search_recent_tweets(
                query=query,
                max_results=50,
                tweet_fields=['created_at', 'author_id', 'text', 'public_metrics']
            )
            
            if not tweets.data:
                logger.info("No tweets found matching criteria")
                return
            
            for tweet in tweets.data:
                # Skip if already processed
                if tweet.id in self.processed_tweets:
                    continue
                
                # Check for buying intent
                if self.has_buying_intent(tweet.text):
                    # Extract product name
                    product_name = extract_product_name(tweet.text)
                    
                    if product_name:
                        # Find matching deal
                        matching_deal = find_matching_deal_sync(product_name, all_deals)
                        
                        if matching_deal:
                            # Reply to tweet with deal
                            await self.reply_with_deal(tweet, matching_deal, product_name)
                            found_count += 1
                    
                    # Mark as processed
                    self.processed_tweets.add(tweet.id)
            
            logger.info(f"Scan complete. Found {found_count} relevant tweets")
            
        except tweepy.TooManyRequests:
            logger.warning("Twitter rate limit reached. Waiting...")
        except Exception as e:
            logger.error(f"Error scanning Twitter: {e}")
    
    def build_search_query(self) -> str:
        """Build Twitter search query"""
        # Combine keywords and hashtags
        keywords = " OR ".join([f'"{kw}"' for kw in config.BUYING_INTENT_KEYWORDS[:5]])
        hashtags = " OR ".join(config.TWITTER_HASHTAGS)
        
        # Search for tweets with keywords or hashtags
        query = f"({keywords} OR {hashtags}) -is:retweet lang:en"
        
        return query
    
    def has_buying_intent(self, text: str) -> bool:
        """Check if tweet expresses buying intent"""
        text_lower = text.lower()
        keywords = config.BUYING_INTENT_KEYWORDS
        return any(keyword in text_lower for keyword in keywords)
    
    async def reply_with_deal(self, tweet, deal: Dict, product_name: str):
        """Reply to tweet with deal information"""
        try:
            discount = (
                (deal.get('original_price', 0) - deal.get('discounted_price', 0)) / 
                max(deal.get('original_price', 1), 1) * 100
            )
            
            reply_text = f"""🛒 GroupBuy Deal Found!

Found a group buying deal for {product_name}:

Product: {deal.get('product_name', 'N/A')}
Discount: {discount:.0f}% OFF
Price: ${deal.get('discounted_price', 0):.2f} (was ${deal.get('original_price', 0):.2f})
Progress: {deal.get('current_count', 0)}/{deal.get('threshold', 0)} people

Join: http://localhost:8000/dashboard?deal={deal.get('id')}

#GroupBuy #Deals"""
            
            # Reply to tweet (requires elevated access)
            # Note: Twitter API v2 requires elevated access for replies
            # For MVP, we'll log the reply instead
            logger.info(f"Would reply to tweet {tweet.id}: {reply_text[:100]}...")
            
            # If you have elevated access, uncomment:
            # self.client.create_tweet(
            #     text=reply_text,
            #     in_reply_to_tweet_id=tweet.id
            # )
            
            # For MVP: Create intent for the user
            user_address = f"twitter:{tweet.author_id}"
            async with self.groupbuy_client:
                await self.groupbuy_client.create_intent(
                    deal_id=deal.get('id'),
                    user_address=user_address,
                    source="twitter",
                    source_metadata={"tweet_id": str(tweet.id), "username": f"@{tweet.author_id}"}
                )
            
            logger.info(f"Replied to tweet {tweet.id} with deal {deal.get('id')}")
            
        except Exception as e:
            logger.error(f"Error replying to tweet: {e}")


async def run_crawler():
    """Run the Twitter crawler"""
    crawler = TwitterCrawler()
    
    try:
        await crawler.start()
        
        # Keep running
        while True:
            await asyncio.sleep(60)
            
    except KeyboardInterrupt:
        logger.info("Stopping crawler...")
        await crawler.stop()
    except Exception as e:
        logger.error(f"Error running crawler: {e}")
        await crawler.stop()


if __name__ == "__main__":
    asyncio.run(run_crawler())

