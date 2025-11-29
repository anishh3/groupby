@echo off
REM GroupBuy Platform Test Script for Windows
REM This script runs the test scenarios

echo ==========================================
echo GroupBuy Platform - Test Script
echo ==========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Error: Virtual environment not found. Please run start.bat first.
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if server is running
echo Checking if server is running...
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo Error: Server is not running. Please start the server first:
    echo   start.bat
    echo   or
    echo   uvicorn app.main:app --reload
    exit /b 1
)

echo Server is running!
echo.
echo Running test scenarios...
echo.

REM Run test scenarios
python tests/test_scenarios.py

echo.
echo ==========================================
echo Tests complete!
echo ==========================================

