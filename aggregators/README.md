# GroupBuy Twitter Aggregator

Automated Twitter/X crawler that monitors social media for buying intent and automatically connects users to GroupBuy deals.

## Features

- 🐦 **Twitter/X Crawler**: Scans Twitter for group-buy discussions and buying signals
- 🔗 **Auto-Integration**: Automatically creates intents in GroupBuy backend
- 📊 **Smart Matching**: Fuzzy product name matching to find relevant deals
- 🏷️ **Hashtag Monitoring**: Tracks #GroupBuy, #BulkBuy, #DealsAlert, and more
- ⏰ **Scheduled Scans**: Automatically scans every 10 minutes

## Quick Start

### 1. Install Dependencies

```bash
cd aggregators
pip install -r requirements.txt
```

### 2. Configure Environment

Create `.env` file in `aggregators/` folder:

```env
# GroupBuy Backend
GROUPBUY_API_BASE=http://localhost:8000/api/v1

# Twitter/X Crawler
TWITTER_BEARER_TOKEN=your_twitter_bearer_token
TWITTER_API_KEY=your_api_key (optional, for replies)
TWITTER_API_SECRET=your_api_secret (optional, for replies)
TWITTER_ACCESS_TOKEN=your_access_token (optional, for replies)
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret (optional, for replies)

# Aggregator Settings
SCAN_INTERVAL_SECONDS=600
KEYWORD_SIMILARITY_THRESHOLD=0.6
```

### 3. Get Twitter Credentials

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

### 4. Run Aggregator

**Option 1: Using Python**
```bash
cd aggregators
python main.py
```

**Option 2: Using Batch File (Windows)**
```bash
start_twitter.bat
```

## How It Works

1. **Monitoring**: Crawler scans Twitter every 10 minutes
2. **Detection**: Searches for buying intent keywords and hashtags
3. **Matching**: Finds matching deals in GroupBuy backend
4. **Integration**: Creates user intents automatically
5. **Notification**: Replies to tweets with deal information (if configured)

## Keywords Monitored

- "group buy"
- "bulk discount"
- "anyone buying"
- "want to buy"
- "looking to buy"
- "interested in buying"
- "bulk purchase"
- "group purchase"
- "discount code"
- "deal alert"
- "best price"
- "cheapest"

## Hashtags Monitored

- #GroupBuy
- #BulkBuy
- #DealsAlert
- #GroupPurchase
- #BulkDiscount

## Testing

### Test Configuration
```bash
python test_quick.py
```

### Test Connection
```bash
python test_connection.py
```

### Test Initialization
```bash
python test_run.py
```

### Check Status
```bash
python check_status.py
```

## Requirements

- Python 3.11+
- Twitter Developer Account
- GroupBuy Backend running (http://localhost:8000)

## Troubleshooting

**Twitter API Errors:**
- Verify Bearer Token is correct
- Check rate limits (Twitter has strict limits)
- Ensure app has proper permissions

**Backend Connection:**
- Verify backend is running: `curl http://localhost:8000/health`
- Check `GROUPBUY_API_BASE` in `.env`

**No Deals Found:**
- Create some deals in the backend first
- Check product name matching threshold

## Configuration Options

- `SCAN_INTERVAL_SECONDS`: How often to scan Twitter (default: 600 = 10 minutes)
- `KEYWORD_SIMILARITY_THRESHOLD`: Product name matching threshold (default: 0.6)

## For Hackathon Demo

Show judges:
1. Twitter crawler finding buying intent tweets
2. Automatic intent creation in backend
3. Real-time deal matching
4. Replies to tweets with deal links (if configured)

The aggregator integrates seamlessly with your GroupBuy backend!
