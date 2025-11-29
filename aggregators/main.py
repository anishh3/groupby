"""
Main entry point for running Twitter aggregator
"""

import asyncio
import logging
import sys
from aggregators.twitter_crawler.crawler import run_crawler

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main function to run Twitter aggregator"""
    logger.info("Starting Twitter/X Crawler...")
    logger.info("Monitoring Twitter for buying intent signals...")
    asyncio.run(run_crawler())


if __name__ == "__main__":
    main()

