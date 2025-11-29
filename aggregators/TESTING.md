# Testing Guide - Social Media Aggregators

## Prerequisites

1. **Backend must be running:**
   ```bash
   cd C:\Users\anish\groupby
   uvicorn app.main:app --reload
   ```
   Verify: http://localhost:8000/health

2. **Create test deals:**
   - Go to http://localhost:8000/dashboard
   - Login as vendor
   - Create deals (e.g., "iPhone 15", "Adobe Creative Cloud", "Gaming Headset")

3. **Install dependencies:**
   ```bash
   cd aggregators
   pip install -r requirements.txt
   ```

## Testing Discord Bot

### Step 1: Get Discord Bot Token

1. Go to https://discord.com/developers/applications
2. Create New Application (or use existing)
3. Go to "Bot" section
4. Create bot and copy token
5. Enable "MESSAGE CONTENT INTENT" (required!)
6. Go to "OAuth2" → "URL Generator"
7. Select: `bot` scope
8. Select permissions:
   - ✅ Send Messages
   - ✅ Read Message History
   - ✅ Embed Links
9. Copy URL and open in browser
10. Add bot to your test server

### Step 2: Configure

Create `aggregators/.env` file:
```env
GROUPBUY_API_BASE=http://localhost:8000/api/v1
DISCORD_BOT_TOKEN=your_discord_bot_token_here
DISCORD_COMMAND_PREFIX=!
```

### Step 3: Start Bot

```bash
cd aggregators
python -m aggregators.main --discord
```

You should see:
```
INFO - Starting GroupBuy Discord Bot...
INFO - Connected to GroupBuy backend
INFO - BotName has connected to Discord!
```

### Step 4: Test Commands

In your Discord server:

1. **Test !deals:**
   ```
   !deals
   ```
   Expected: Bot shows all active deals in embed

2. **Test !search:**
   ```
   !search iPhone
   ```
   Expected: Bot shows matching deals for iPhone

3. **Test !join:**
   ```
   !join <deal_id>
   ```
   (Get deal_id from !deals command)
   Expected: Bot confirms you joined the deal

4. **Test !help:**
   ```
   !help
   ```
   Expected: Bot shows all commands

### Step 5: Test Auto-Detection

Type messages with buying intent:

1. **Test message 1:**
   ```
   I'm looking to buy an iPhone 15
   ```
   Expected: Bot auto-responds with deal if iPhone deal exists

2. **Test message 2:**
   ```
   Anyone doing a group buy for Adobe Creative Cloud?
   ```
   Expected: Bot detects and responds

3. **Test message 3:**
   ```
   Want to buy a gaming headset, any bulk discounts?
   ```
   Expected: Bot finds and shares relevant deals

### Step 6: Verify Backend Integration

1. Check backend logs - should see API calls
2. Go to dashboard → Check if intents were created
3. Verify source shows "discord"

## Testing Reddit Crawler

### Step 1: Get Reddit Credentials

1. Go to https://www.reddit.com/prefs/apps
2. Click "create another app..." or "create app"
3. Fill in:
   - Name: GroupBuyAggregator
   - Type: **script**
   - Description: Test aggregator
   - Redirect URI: http://localhost:8000
4. Click "create app"
5. Copy Client ID (under app name)
6. Copy Secret (the "secret" field)

### Step 2: Configure

Add to `aggregators/.env`:
```env
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_secret
REDDIT_USER_AGENT=GroupBuyAggregator/1.0
```

### Step 3: Start Crawler

```bash
cd aggregators
python -m aggregators.main --reddit
```

You should see:
```
INFO - Starting Reddit Crawler...
INFO - Connected to GroupBuy backend
INFO - Reddit Crawler started. Monitoring subreddits...
INFO - Scanning Reddit subreddits...
```

### Step 4: Test on Reddit

**Option A: Test on Your Own Subreddit (Recommended)**

1. Create a test subreddit (or use existing)
2. Create a test post:
   ```
   Title: Looking for group buy on iPhone 15
   Body: Anyone interested in doing a group buy? Looking for the best price.
   ```
3. Wait 5 minutes (or manually trigger scan)
4. Check post comments - bot should comment with deal link

**Option B: Test on Public Subreddit**

1. Go to r/deals or r/productrecommendations
2. Find a post about buying something
3. Wait for crawler to scan (every 5 minutes)
4. Bot will comment if it finds matching deals

### Step 5: Verify Comments

1. Check Reddit post - should see bot comment
2. Comment should include:
   - Product name
   - Discount %
   - Price
   - Progress (X/Y people)
   - Link to dashboard

### Step 6: Test Duplicate Prevention

1. Create another post with same product
2. Bot should comment once
3. Create same post again - bot should NOT comment (already processed)

## Quick Test Script

Create a test script to verify everything works:

```python
# test_aggregators.py
import asyncio
from aggregators.shared.groupbuy_client import GroupBuyClient

async def test_backend_connection():
    async with GroupBuyClient() as client:
        # Test health
        is_healthy = await client.health_check()
        print(f"Backend healthy: {is_healthy}")
        
        # Test get deals
        deals = await client.get_all_deals()
        print(f"Found {len(deals)} active deals")
        
        # Test search
        if deals:
            product = deals[0].get('product_name', '')
            matches = await client.search_deals(product)
            print(f"Search for '{product}': {len(matches)} matches")

if __name__ == "__main__":
    asyncio.run(test_backend_connection())
```

Run: `python test_aggregators.py`

## Testing Checklist

### Discord Bot:
- [ ] Bot connects to Discord
- [ ] Bot shows "online" status
- [ ] `!deals` command works
- [ ] `!search <product>` command works
- [ ] `!join <deal_id>` command works
- [ ] Auto-detection responds to buying intent
- [ ] Intents created in backend
- [ ] No errors in console

### Reddit Crawler:
- [ ] Crawler starts without errors
- [ ] Connects to Reddit API
- [ ] Scans subreddits successfully
- [ ] Detects buying intent in posts
- [ ] Posts comments with deal links
- [ ] Avoids duplicate comments
- [ ] Tracks processed posts
- [ ] No rate limit errors

## Common Issues & Fixes

### Discord Bot Issues:

**"MESSAGE CONTENT INTENT required":**
- Go to Discord Developer Portal
- Bot → Privileged Gateway Intents
- Enable "MESSAGE CONTENT INTENT"

**Bot not responding:**
- Check bot is online (green dot)
- Verify bot has permissions in server
- Check console for errors

**"Backend not reachable":**
- Verify backend is running
- Check URL in .env file
- Test: `curl http://localhost:8000/health`

### Reddit Crawler Issues:

**"Reddit credentials not configured":**
- Check .env file has REDDIT_CLIENT_ID and SECRET
- Verify credentials are correct

**Rate limit errors:**
- Reddit limits: 60 requests/minute
- Crawler respects this automatically
- Wait a few minutes and try again

**No comments posted:**
- Check if post already has comment from bot
- Verify subreddit allows bots
- Check logs for errors
- Ensure deals exist in backend

## Manual Testing Steps

### Test 1: End-to-End Discord Flow

1. Start backend
2. Create deal: "iPhone 15" with 20% discount
3. Start Discord bot
4. In Discord: Type "I'm looking to buy an iPhone 15"
5. Bot should respond with deal
6. Check dashboard - intent should be created

### Test 2: End-to-End Reddit Flow

1. Start backend
2. Create deal: "Gaming Headset" with 15% discount
3. Start Reddit crawler
4. Create Reddit post: "Looking for group buy on gaming headset"
5. Wait 5 minutes
6. Bot should comment with deal link
7. Check dashboard - intent should be created

### Test 3: Multiple Deals

1. Create 5 different deals
2. Test `!deals` - should show all 5
3. Test `!search` for each product
4. Verify all work correctly

## Performance Testing

1. **Load test:**
   - Create 20+ deals
   - Test `!deals` - should handle gracefully
   - Check response time

2. **Concurrent users:**
   - Multiple people use `!deals` at once
   - Bot should handle all requests

3. **Reddit rate limits:**
   - Monitor for rate limit errors
   - Should not exceed 60 requests/minute

## Success Criteria

✅ Discord bot responds to all commands
✅ Auto-detection works for buying intent
✅ Reddit crawler finds and comments on posts
✅ Intents created in backend with correct source
✅ No errors in logs
✅ Handles edge cases (no deals, errors, etc.)

## Next Steps After Testing

1. Monitor logs for any issues
2. Adjust keywords if needed
3. Add more subreddits to monitor
4. Fine-tune product matching
5. Deploy to production servers

