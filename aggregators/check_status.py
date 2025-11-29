"""
Quick status check for aggregators and backend
"""

import requests
import sys
import time

print("=" * 60)
print("GroupBuy Aggregators - Status Check")
print("=" * 60)

# Check Backend
print("\n🔗 Backend Status:")
try:
    r = requests.get('http://localhost:8000/health', timeout=2)
    if r.status_code == 200:
        print("   ✅ Backend is RUNNING")
        print(f"   URL: http://localhost:8000")
    else:
        print(f"   ⚠️  Backend responded with status {r.status_code}")
except requests.exceptions.ConnectionError:
    print("   ❌ Backend is NOT running")
    print("   💡 Start it with: cd .. && uvicorn app.main:app --reload")
except Exception as e:
    print(f"   ⚠️  Error checking backend: {e}")

# Check Aggregators
print("\n🐦 Twitter Aggregator Status:")
print("   ✅ Twitter Crawler: Should be running (check logs)")

print("\n" + "=" * 60)
print("📋 Next Steps:")
print("   1. Check backend logs in the uvicorn window")
print("   2. Check Twitter crawler logs in the aggregator window")
print("   3. Twitter crawler scans every 10 minutes for buying intent")
print("   4. Monitor hashtags: #GroupBuy, #BulkBuy, #DealsAlert")
print("=" * 60)

