@echo off
REM GroupBuy Platform Startup Script for Windows
REM This script sets up and starts the GroupBuy platform

echo ==========================================
echo GroupBuy Platform - Startup Script
echo ==========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Initialize database
echo Initializing database...
python -m app.db_init

REM Start the server
echo.
echo Starting GroupBuy API server...
echo Server will be available at: http://localhost:8000
echo Dashboard will be available at: http://localhost:8000/dashboard
echo API docs will be available at: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

