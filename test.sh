#!/bin/bash

# GroupBuy Platform Test Script
# This script runs the test scenarios

echo "=========================================="
echo "GroupBuy Platform - Test Script"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found. Please run start.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if server is running
echo "Checking if server is running..."
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "Error: Server is not running. Please start the server first:"
    echo "  ./start.sh"
    echo "  or"
    echo "  uvicorn app.main:app --reload"
    exit 1
fi

echo "Server is running!"
echo ""
echo "Running test scenarios..."
echo ""

# Run test scenarios
python tests/test_scenarios.py

echo ""
echo "=========================================="
echo "Tests complete!"
echo "=========================================="

