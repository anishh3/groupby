"""
Configuration for social media aggregators
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Aggregator configuration"""
    
    # GroupBuy Backend
    GROUPBUY_API_BASE = os.getenv("GROUPBUY_API_BASE", "http://localhost:8000/api/v1")
    
    # Discord Bot
    DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
    DISCORD_COMMAND_PREFIX = os.getenv("DISCORD_COMMAND_PREFIX", "!")
    
    # Twitter/X Crawler
    TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
    TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
    TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN", "")
    TWITTER_ACCESS_TOKEN_SECRET = os.getenv("TWITTER_ACCESS_TOKEN_SECRET", "")
    TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")
    
    # Aggregator Settings
    SCAN_INTERVAL_SECONDS = int(os.getenv("SCAN_INTERVAL_SECONDS", "600"))  # 10 minutes for Twitter
    KEYWORD_SIMILARITY_THRESHOLD = float(os.getenv("KEYWORD_SIMILARITY_THRESHOLD", "0.6"))
    
    # Twitter Hashtags to Monitor
    TWITTER_HASHTAGS = [
        "#GroupBuy",
        "#BulkBuy",
        "#DealsAlert",
        "#GroupPurchase",
        "#BulkDiscount"
    ]
    
    # Keywords to detect buying intent
    BUYING_INTENT_KEYWORDS = [
        "group buy",
        "bulk discount",
        "anyone buying",
        "want to buy",
        "looking to buy",
        "interested in buying",
        "bulk purchase",
        "group purchase",
        "discount code",
        "deal alert",
        "best price",
        "cheapest"
    ]


config = Config()

