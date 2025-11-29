#!/bin/bash

# GroupBuy Platform Startup Script
# This script sets up and starts the GroupBuy platform

echo "=========================================="
echo "GroupBuy Platform - Startup Script"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Initialize database
echo "Initializing database..."
python -m app.db_init

# Start the server
echo ""
echo "Starting GroupBuy API server..."
echo "Server will be available at: http://localhost:8000"
echo "Dashboard will be available at: http://localhost:8000/dashboard"
echo "API docs will be available at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

