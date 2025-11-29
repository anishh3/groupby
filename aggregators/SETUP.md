# Quick Setup Guide - Social Media Aggregators

## Step 1: Install Dependencies

```bash
cd aggregators
pip install -r requirements.txt
```

## Step 2: Get Credentials

### Discord Bot (Required for Discord)

1. Go to https://discord.com/developers/applications
2. Click "New Application"
3. Name it "GroupBuy Bot"
4. Go to "Bot" section (left sidebar)
5. Click "Add Bot"
6. Copy the "Token" (click "Reset Token" if needed)
7. Under "Privileged Gateway Intents", enable:
   - ✅ MESSAGE CONTENT INTENT (required to read messages)
8. Go to "OAuth2" → "URL Generator"
9. Select scopes: `bot`
10. Select permissions:
    - Send Messages
    - Read Message History
    - Embed Links
    - Use External Emojis
11. Copy the generated URL
12. Open URL in browser and add bot to your server

### Twitter/X Crawler (Required for Twitter)

1. Go to https://developer.twitter.com/en/portal/dashboard
2. Sign in with your Twitter account
3. Create a new Project and App
4. For read-only access (search tweets):
   - Go to "Keys and tokens"
   - Copy "Bearer Token"
5. For full access (reply to tweets):
   - Also copy: API Key, API Secret
   - Generate Access Token and Secret
   - Enable "Read and Write" permissions

## Step 3: Configure Environment

Update `.env` file in `aggregators/` folder:

```env
# GroupBuy Backend
GROUPBUY_API_BASE=http://localhost:8000/api/v1

# Discord Bot
DISCORD_BOT_TOKEN=paste_your_discord_token_here
DISCORD_COMMAND_PREFIX=!

# Twitter/X Crawler
TWITTER_BEARER_TOKEN=paste_your_bearer_token_here
TWITTER_API_KEY=paste_your_api_key_here
TWITTER_API_SECRET=paste_your_api_secret_here
TWITTER_ACCESS_TOKEN=paste_your_access_token_here
TWITTER_ACCESS_TOKEN_SECRET=paste_your_access_token_secret_here
```

## Step 4: Start Backend

Make sure GroupBuy backend is running:

```bash
cd C:\Users\anish\groupby
uvicorn app.main:app --reload
```

Verify: http://localhost:8000/health

## Step 5: Run Aggregators

### Option 1: Run Discord Bot Only

```bash
cd aggregators
python -m aggregators.main --discord
```

Or use batch file:
```bash
start_discord.bat
```

### Option 2: Run Twitter Crawler Only

```bash
cd aggregators
python -m aggregators.main --twitter
```

Or use batch file:
```bash
start_twitter.bat
```

### Option 3: Run Both

```bash
cd aggregators
python -m aggregators.main --all
```

Or use batch file:
```bash
start_all.bat
```

## Testing

### Test Discord Bot:

1. Start bot: `python -m aggregators.main --discord`
2. Bot should show "Connected to Discord!"
3. In Discord server, type: `!deals`
4. Bot should respond with all active deals
5. Type: "I'm looking to buy an iPhone"
6. Bot should auto-detect and respond with deals

### Test Twitter Crawler:

1. Start crawler: `python -m aggregators.main --twitter`
2. Should see "Twitter Crawler started"
3. Crawler scans Twitter every 10 minutes
4. Finds tweets with buying intent
5. Creates intents in backend

## Troubleshooting

**Discord Bot not responding:**
- Check bot token in `.env`
- Verify bot has permissions in server
- Check MESSAGE CONTENT INTENT is enabled

**Twitter Crawler not working:**
- Verify Bearer Token is correct
- Check rate limits (Twitter has strict limits)
- Ensure backend is running

**No deals found:**
- Verify backend has active deals
- Check backend URL in config
- Test backend: `curl http://localhost:8000/api/v1/users/deals`

## What's Created

✅ **Discord Bot** - Monitors Discord, responds to buying intent
✅ **Twitter Crawler** - Scans Twitter, replies with deals
✅ **Shared Client** - Connects to GroupBuy backend
✅ **Auto-Matching** - Finds deals matching product names
✅ **Intent Creation** - Automatically creates intents in backend

## Next Steps

1. Test both aggregators
2. Monitor logs for any errors
3. Create deals in backend to test matching
4. Adjust keywords in `config.py` if needed
5. Monitor Twitter hashtags

## For Hackathon Demo

Show judges:
1. Discord bot responding to buying intent
2. Twitter crawler finding and replying to tweets
3. Automatic intent creation in backend
4. Real-time deal matching

All aggregators integrate seamlessly with your GroupBuy backend!
