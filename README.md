# GroupBuy - Agentic AI-Powered Group-Buying Platform

An agentic AI-powered group-buying platform where vendors list discounted products, AI agents aggregate user demand from dApps, browser extensions, and social/media signals, and the system automatically executes on-chain purchases when thresholds are met.

## 🚀 Quick Start (< 5 minutes)

### Option 1: Automated Setup (Recommended)

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

The script will:
1. Create a virtual environment
2. Install all dependencies
3. Initialize the database
4. Start the API server

### Option 2: Manual Setup

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize database:**
   ```bash
   python -m app.db_init
   ```

4. **Start server:**
   ```bash
   uvicorn app.main:app --reload
   ```

## 📍 Access Points

Once running, access:
- **API Server:** http://localhost:8000
- **Dashboard:** http://localhost:8000/dashboard
- **API Documentation:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

## 🧪 Testing

Run the automated test scenarios:

**Windows:**
```bash
test.bat
```

**Linux/Mac:**
```bash
chmod +x test.sh
./test.sh
```

Or manually:
```bash
python tests/test_scenarios.py
```

## 📋 Project Phases

### ✅ Phase 1: Project Setup
- FastAPI web framework
- SQLAlchemy ORM with SQLite database
- Aptos SDK for blockchain integration
- LangChain for AI agent capabilities
- Project structure and configuration

### ✅ Phase 2: Database Models
- SQLAlchemy models: Deal, UserIntent, SettlementEvent, RefundEvent
- UUID primary keys for all models
- Timestamps (created_at, updated_at) on all models
- Status fields with enumerations
- Database relationships and foreign keys

### ✅ Phase 3: Aptos Blockchain Client
- Async/await methods: `check_deal_status`, `submit_settlement`, `submit_refund`
- Mock responses for MVP testing
- Ready for real blockchain integration

### ✅ Phase 4: Autonomous AI Agent
- LangChain-powered monitoring agent
- Monitors deals every 10 seconds
- Automatically settles when threshold met
- Automatically refunds when deals expire
- Comprehensive logging of all decisions

### ✅ Phase 5: Vendor API Endpoints
- `POST /api/v1/vendors/deals` - Create deal
- `GET /api/v1/vendors/deals` - List vendor's deals
- `GET /api/v1/vendors/deals/{id}` - Get deal details
- `GET /api/v1/vendors/deals/{id}/analytics` - Get deal analytics
- Full validation and error handling

### ✅ Phase 6: User API Endpoints
- `POST /api/v1/users/intents` - Join deal (soft intent)
- `POST /api/v1/users/intents/{id}/commit` - Commit money (hard intent)
- `GET /api/v1/users/deals` - List available deals
- `GET /api/v1/users/deals/{id}` - Get deal details
- `GET /api/v1/users/intents` - Get user's intent history
- Soft and hard intent tracking

### ✅ Phase 7: Web Dashboard
- Single-page HTML dashboard with vanilla JavaScript
- Vendor form for creating deals
- User dashboard for browsing and joining deals
- Auto-refresh every 2 seconds
- Progress bars showing deal progress
- Real-time status updates

### ✅ Phase 8: Test Scenarios
- Automated test scenarios for manual verification
- Tests vendor creation → user joining → agent settlement flow
- Database and log verification
- Expiration and refund testing

### ✅ Phase 9: Aptos Move Smart Contract
- `Deal` struct with all deal information
- `UserCommitment` struct for tracking commitments
- Functions: `create_deal`, `user_commit`, `settle_deal`, `get_status`
- Located in `move/GroupBuy/`

### ✅ Phase 10: Documentation & Scripts
- Comprehensive README
- Startup scripts (start.sh / start.bat)
- Test scripts (test.sh / test.bat)
- Environment configuration template

## 📁 Project Structure

```
groupby/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application with lifespan management
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database setup
│   ├── db_init.py           # Database initialization script
│   ├── models/              # SQLAlchemy models
│   │   ├── base.py          # Base model with common fields
│   │   ├── deal.py          # Deal model
│   │   ├── user_intent.py   # UserIntent model
│   │   ├── settlement_event.py  # SettlementEvent model
│   │   └── refund_event.py  # RefundEvent model
│   ├── schemas/             # Pydantic schemas
│   │   ├── deal.py          # Deal schemas
│   │   └── user_intent.py   # UserIntent schemas
│   ├── services/            # Business logic
│   │   ├── aptos_client.py  # Aptos blockchain client
│   │   └── ai_agent.py      # Autonomous AI agent
│   ├── api/                 # API routes
│   │   ├── vendors.py       # Vendor endpoints
│   │   └── users.py         # User endpoints
│   └── utils/               # Utility functions
├── static/
│   └── dashboard.html       # Web dashboard
├── tests/
│   └── test_scenarios.py    # Test scenarios
├── move/
│   └── GroupBuy/            # Aptos Move smart contract
│       ├── Move.toml
│       └── sources/
│           └── groupbuy.move
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
├── start.sh / start.bat     # Startup scripts
├── test.sh / test.bat       # Test scripts
└── README.md                # This file
```

## 🔌 API Endpoints

### Vendor Endpoints

- `POST /api/v1/vendors/deals` - Create a new deal
- `GET /api/v1/vendors/deals?vendor_address={addr}` - Get vendor's deals
- `GET /api/v1/vendors/deals/{deal_id}` - Get deal details
- `GET /api/v1/vendors/deals/{deal_id}/analytics` - Get deal analytics

### User Endpoints

- `POST /api/v1/users/intents` - Join a deal (soft intent)
- `POST /api/v1/users/intents/{intent_id}/commit` - Commit money (hard intent)
- `GET /api/v1/users/deals` - List available deals
- `GET /api/v1/users/deals/{deal_id}` - Get deal details
- `GET /api/v1/users/intents?user_address={addr}` - Get user's intent history
- `GET /api/v1/users/intents/{intent_id}` - Get intent details

## 🗄️ Database Models

### Deal
- Represents a group-buying deal with vendor, product, pricing, and threshold information
- Status: DRAFT, ACTIVE, THRESHOLD_MET, SETTLED, EXPIRED, CANCELLED
- Tracks current participant count and expiration

### UserIntent
- Represents a user's intent to participate in a deal
- Status: PENDING, COMMITTED, SETTLED, REFUNDED, CANCELLED
- Tracks source (dapp, extension, social) for AI aggregation

### SettlementEvent
- Records when a deal is settled/executed on-chain
- Status: PENDING, PROCESSING, COMPLETED, FAILED, REVERTED
- Stores transaction hash and settlement details

### RefundEvent
- Records refunds issued to users
- Status: PENDING, PROCESSING, COMPLETED, FAILED
- Reasons: DEAL_EXPIRED, DEAL_CANCELLED, THRESHOLD_NOT_MET, etc.

## 🤖 AI Agent

The autonomous AI agent:
- Monitors all active deals every 10 seconds
- Automatically settles deals when threshold is met
- Automatically refunds users when deals expire
- Uses LangChain for decision-making
- Logs all decisions and reasoning

## 🔗 Blockchain Integration

### Aptos Client
- Async/await methods for blockchain operations
- Mock mode for MVP testing
- Ready for real blockchain integration

### Move Smart Contract
- Located in `move/GroupBuy/`
- Implements Deal and UserCommitment structs
- Functions: create_deal, user_commit, settle_deal, get_status

## 🛠️ Development

### Environment Variables

Copy `.env.example` to `.env` and configure:
- Database URL
- Aptos node URL
- OpenAI API key (for AI agent)
- LangChain API key (optional)

### Database Management

Initialize database:
```bash
python -m app.db_init
```

Reset database (WARNING: deletes all data):
```bash
python -m app.db_init reset
```

### Code Quality

- Format code: `black app/`
- Lint code: `flake8 app/`
- Run tests: `pytest`

## 📝 Example Usage

### 1. Vendor Creates Deal

```bash
curl -X POST http://localhost:8000/api/v1/vendors/deals \
  -H "Content-Type: application/json" \
  -d '{
    "vendor_address": "0x123...",
    "product_name": "Premium Headphones",
    "original_price": 299.99,
    "discounted_price": 199.99,
    "threshold": 5,
    "expires_in_hours": 24
  }'
```

### 2. User Joins Deal

```bash
curl -X POST http://localhost:8000/api/v1/users/intents \
  -H "Content-Type: application/json" \
  -d '{
    "deal_id": "deal-uuid",
    "user_address": "0x456...",
    "quantity": 1
  }'
```

### 3. User Commits Money

```bash
curl -X POST http://localhost:8000/api/v1/users/intents/{intent_id}/commit \
  -H "Content-Type: application/json" \
  -d '{
    "commitment_transaction_hash": "0x789..."
  }'
```

### 4. AI Agent Automatically Settles

When threshold is met, the AI agent automatically:
- Detects the threshold has been reached
- Submits settlement transaction to blockchain
- Updates all user intents to SETTLED
- Creates settlement event record

## 🎯 Key Features

- ✅ **Autonomous AI Agent** - Monitors and manages deals automatically
- ✅ **Multi-Source Aggregation** - Tracks intents from dApps, extensions, and social
- ✅ **Blockchain Integration** - Ready for Aptos on-chain execution
- ✅ **Real-time Dashboard** - Web interface with auto-refresh
- ✅ **Comprehensive API** - Full REST API for vendors and users
- ✅ **Test Scenarios** - Automated testing for verification
- ✅ **Smart Contracts** - Move contract for on-chain logic

## 📄 License

This project is part of a hackathon submission.

## 🙏 Acknowledgments

Built with:
- FastAPI
- SQLAlchemy
- LangChain
- Aptos SDK
- Vanilla JavaScript

---

**Ready to use in < 5 minutes!** Just run `start.sh` or `start.bat` and visit http://localhost:8000/dashboard
