# Quick Start Guide - How to Run GroupBuy Platform

## 🚀 Method 1: Automated Script (Easiest - Recommended)

### For Windows:
1. Open PowerShell or Command Prompt in the project directory
2. Run:
   ```bash
   start.bat
   ```

### For Linux/Mac:
1. Open Terminal in the project directory
2. Make the script executable (first time only):
   ```bash
   chmod +x start.sh
   ```
3. Run:
   ```bash
   ./start.sh
   ```

The script will automatically:
- ✅ Create virtual environment
- ✅ Install all dependencies
- ✅ Initialize database
- ✅ Start the server

---

## 📝 Method 2: Manual Setup (Step by Step)

### Step 1: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Initialize Database

```bash
python -m app.db_init
```

### Step 4: Start the Server

```bash
uvicorn app.main:app --reload
```

---

## 🌐 Access the Platform

Once the server is running, open your browser:

- **🌐 Dashboard:** http://localhost:8000/dashboard
- **📚 API Documentation:** http://localhost:8000/docs
- **🔍 Health Check:** http://localhost:8000/health
- **🔌 API Base URL:** http://localhost:8000/api/v1

---

## 🧪 Test the Platform

### Option 1: Use the Test Script

**Windows:**
```bash
test.bat
```

**Linux/Mac:**
```bash
chmod +x test.sh
./test.sh
```

### Option 2: Manual Testing

1. Open the dashboard: http://localhost:8000/dashboard
2. **Vendor Tab:**
   - Enter a vendor address (e.g., `0x1234567890abcdef1234567890abcdef12345678`)
   - Fill in product details
   - Click "Create Deal"
3. **User Tab:**
   - Enter your wallet address
   - Find a deal and note its ID
   - Enter the deal ID and quantity
   - Click "Join Deal"
4. Wait ~10 seconds for the AI agent to process

---

## 📋 What Happens When You Run It

1. **Server Starts:** FastAPI server runs on port 8000
2. **AI Agent Starts:** Autonomous agent begins monitoring deals every 10 seconds
3. **Database Initialized:** SQLite database created with all tables
4. **API Ready:** All endpoints available at `/api/v1/`

---

## 🛠️ Troubleshooting

### Port 8000 Already in Use
If you get an error about port 8000 being in use:
```bash
uvicorn app.main:app --reload --port 8001
```
Then access at: http://localhost:8001

### Python Not Found
Make sure Python 3.8+ is installed:
```bash
python --version
```

### Dependencies Installation Fails
Try upgrading pip first:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Database Errors
Reset the database:
```bash
python -m app.db_init reset
```

---

## 🎯 Quick Test Flow

1. **Start the server** (use `start.bat` or `start.sh`)
2. **Open dashboard:** http://localhost:8000/dashboard
3. **Create a deal:**
   - Go to Vendor tab
   - Fill in form (use any vendor address)
   - Set threshold to 3 (for quick testing)
   - Click "Create Deal"
4. **Join as user:**
   - Go to User tab
   - Enter your address
   - Enter the deal ID from step 3
   - Click "Join Deal"
5. **Wait for settlement:**
   - AI agent checks every 10 seconds
   - When threshold is met, deal auto-settles
   - Check the dashboard for updates

---

## 📞 Need Help?

- Check the logs in the terminal where the server is running
- Visit http://localhost:8000/docs for API documentation
- Check the database file: `groupbuy.db` (SQLite)

---

**That's it! The platform is now running and ready to use! 🎉**

