"""
Shared client for interacting with GroupBuy backend API
"""

import aiohttp
import logging
from typing import List, Dict, Optional
from aggregators.config import config

logger = logging.getLogger(__name__)


class GroupBuyClient:
    """Client for GroupBuy backend API"""
    
    def __init__(self, api_base: str = None):
        self.api_base = api_base or config.GROUPBUY_API_BASE
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_all_deals(self) -> List[Dict]:
        """
        Get all active deals from backend
        """
        try:
            url = f"{self.api_base}/users/deals"
            async with self.session.get(url) as response:
                if response.status == 200:
                    deals = await response.json()
                    # Filter only active deals
                    active_deals = [
                        deal for deal in deals 
                        if deal.get('status') in ['active', 'threshold_met']
                    ]
                    return active_deals
                else:
                    logger.error(f"Failed to fetch deals: HTTP {response.status}")
                    return []
        except Exception as e:
            logger.error(f"Error fetching deals: {e}")
            return []
    
    async def search_deals(self, product_name: str) -> List[Dict]:
        """
        Search for deals matching a product name
        """
        if not product_name:
            return []
        
        all_deals = await self.get_all_deals()
        
        # Simple fuzzy matching
        product_lower = product_name.lower()
        matching_deals = []
        
        for deal in all_deals:
            deal_name = deal.get('product_name', '').lower()
            if product_lower in deal_name or deal_name in product_lower:
                matching_deals.append(deal)
        
        return matching_deals
    
    async def find_best_deal(self, product_name: str) -> Optional[Dict]:
        """
        Find the best matching deal for a product
        """
        matching_deals = await self.search_deals(product_name)
        
        if not matching_deals:
            return None
        
        # Return deal with highest discount
        best_deal = max(
            matching_deals,
            key=lambda d: (
                (d.get('original_price', 0) - d.get('discounted_price', 0)) / 
                max(d.get('original_price', 1), 1)
            )
        )
        
        return best_deal
    
    async def create_intent(
        self,
        deal_id: str,
        user_address: str,
        source: str = "social",
        source_metadata: Optional[Dict] = None
    ) -> Optional[Dict]:
        """
        Create a user intent (soft intent - no money committed)
        """
        try:
            url = f"{self.api_base}/users/intents"
            data = {
                "deal_id": deal_id,
                "user_address": user_address,
                "source": source,
                "source_metadata": str(source_metadata) if source_metadata else None,
                "quantity": 1
            }
            
            async with self.session.post(url, json=data) as response:
                if response.status == 201:
                    return await response.json()
                else:
                    error = await response.text()
                    logger.error(f"Failed to create intent: {error}")
                    return None
        except Exception as e:
            logger.error(f"Error creating intent: {e}")
            return None
    
    async def health_check(self) -> bool:
        """
        Check if backend is healthy
        """
        try:
            url = f"{self.api_base.replace('/api/v1', '')}/health"
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                return response.status == 200
        except:
            return False


# Standalone functions for non-async contexts
def find_matching_deal_sync(product_name: str, deals: List[Dict]) -> Optional[Dict]:
    """
    Synchronous function to find matching deal
    """
    if not product_name:
        return None
    
    product_lower = product_name.lower()
    
    for deal in deals:
        deal_name = deal.get('product_name', '').lower()
        if product_lower in deal_name or deal_name in product_lower:
            return deal
    
    return None


def extract_product_name(text: str, keywords: List[str] = None) -> Optional[str]:
    """
    Extract product name from text using keywords
    """
    if not text:
        return None
    
    if keywords is None:
        keywords = config.BUYING_INTENT_KEYWORDS
    
    text_lower = text.lower()
    
    # Find keyword position
    for keyword in keywords:
        if keyword in text_lower:
            # Try to extract product name around keyword
            idx = text_lower.find(keyword)
            
            # Look for product name before or after keyword
            # Simple heuristic: take next 2-5 words
            words = text.split()
            keyword_idx = -1
            
            for i, word in enumerate(words):
                if keyword in word.lower():
                    keyword_idx = i
                    break
            
            if keyword_idx >= 0:
                # Get words around keyword
                start = max(0, keyword_idx - 3)
                end = min(len(words), keyword_idx + 5)
                product_words = words[start:end]
                
                # Remove common words
                common_words = {'the', 'a', 'an', 'for', 'with', 'and', 'or', 'but', 'to', 'in', 'on', 'at', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'looking', 'buying', 'want', 'anyone', 'group', 'buy', 'discount', 'bulk'}
                product_words = [w for w in product_words if w.lower() not in common_words and len(w) > 2]
                
                if product_words:
                    return ' '.join(product_words[:5])  # Max 5 words
    
    # Fallback: try to extract capitalized words (likely product names)
    words = text.split()
    capitalized = [w for w in words if w and w[0].isupper() and len(w) > 2]
    if capitalized:
        # Filter out common capitalized words
        common_caps = {'I', 'The', 'This', 'That', 'Looking', 'Anyone', 'Want', 'Buy', 'Group', 'Buying'}
        product_words = [w for w in capitalized if w not in common_caps]
        if product_words:
            return ' '.join(product_words[:3])
    
    return None

