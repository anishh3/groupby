"""
Manual test scenarios for GroupBuy platform
Run these to verify: vendor creates → users join → agent settles
"""

import requests
import time
import json
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1"


def print_step(step_num, description):
    """Print a test step"""
    print(f"\n{'='*60}")
    print(f"STEP {step_num}: {description}")
    print('='*60)


def print_response(response, label="Response"):
    """Print API response"""
    print(f"\n{label}:")
    print(f"Status: {response.status_code}")
    try:
        print(f"Data: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Data: {response.text}")


def test_scenario_1():
    """
    Test Scenario 1: Vendor creates deal → Users join → Agent settles
    """
    print("\n" + "="*60)
    print("TEST SCENARIO 1: Full Flow Test")
    print("="*60)
    
    # Step 1: Vendor creates a deal
    print_step(1, "Vendor creates a deal")
    vendor_address = "0x1234567890abcdef1234567890abcdef12345678"
    
    deal_data = {
        "vendor_address": vendor_address,
        "vendor_name": "Test Vendor",
        "product_name": "Premium Headphones",
        "product_description": "High-quality wireless headphones with noise cancellation",
        "original_price": 299.99,
        "discounted_price": 199.99,
        "threshold": 3,  # Low threshold for testing
        "expires_in_hours": 1
    }
    
    response = requests.post(f"{API_BASE}/vendors/deals", json=deal_data)
    print_response(response, "Create Deal Response")
    
    if response.status_code != 201:
        print("❌ Failed to create deal")
        return
    
    deal = response.json()
    deal_id = deal["id"]
    print(f"✅ Deal created with ID: {deal_id}")
    
    # Step 2: User 1 joins (soft intent)
    print_step(2, "User 1 joins the deal (soft intent)")
    user1_address = "0x1111111111111111111111111111111111111111"
    
    intent1_data = {
        "deal_id": deal_id,
        "user_address": user1_address,
        "user_name": "Alice",
        "user_email": "alice@example.com",
        "quantity": 1,
        "source": "dapp"
    }
    
    response = requests.post(f"{API_BASE}/users/intents", json=intent1_data)
    print_response(response, "User 1 Intent Response")
    
    if response.status_code != 201:
        print("❌ Failed to create user intent")
        return
    
    intent1 = response.json()
    intent1_id = intent1["id"]
    print(f"✅ User 1 intent created: {intent1_id}")
    
    # Step 3: User 1 commits money (hard intent)
    print_step(3, "User 1 commits money (hard intent)")
    
    commit_data = {
        "commitment_transaction_hash": "0x" + "a" * 64
    }
    
    response = requests.post(
        f"{API_BASE}/users/intents/{intent1_id}/commit",
        json=commit_data
    )
    print_response(response, "User 1 Commit Response")
    
    if response.status_code != 200:
        print("❌ Failed to commit money")
        return
    
    print("✅ User 1 committed money")
    
    # Step 4: User 2 joins and commits
    print_step(4, "User 2 joins and commits")
    user2_address = "0x2222222222222222222222222222222222222222"
    
    intent2_data = {
        "deal_id": deal_id,
        "user_address": user2_address,
        "user_name": "Bob",
        "quantity": 1,
        "source": "extension"
    }
    
    response = requests.post(f"{API_BASE}/users/intents", json=intent2_data)
    intent2 = response.json()
    intent2_id = intent2["id"]
    
    response = requests.post(
        f"{API_BASE}/users/intents/{intent2_id}/commit",
        json={"commitment_transaction_hash": "0x" + "b" * 64}
    )
    print(f"✅ User 2 joined and committed")
    
    # Step 5: User 3 joins and commits (threshold met)
    print_step(5, "User 3 joins and commits (threshold should be met)")
    user3_address = "0x3333333333333333333333333333333333333333"
    
    intent3_data = {
        "deal_id": deal_id,
        "user_address": user3_address,
        "user_name": "Charlie",
        "quantity": 1,
        "source": "social"
    }
    
    response = requests.post(f"{API_BASE}/users/intents", json=intent3_data)
    intent3 = response.json()
    intent3_id = intent3["id"]
    
    response = requests.post(
        f"{API_BASE}/users/intents/{intent3_id}/commit",
        json={"commitment_transaction_hash": "0x" + "c" * 64}
    )
    print(f"✅ User 3 joined and committed")
    
    # Step 6: Check deal status
    print_step(6, "Check deal status")
    response = requests.get(f"{API_BASE}/vendors/deals/{deal_id}")
    print_response(response, "Deal Status")
    
    deal_status = response.json()
    print(f"Current count: {deal_status['current_count']}")
    print(f"Threshold: {deal_status['threshold']}")
    print(f"Status: {deal_status['status']}")
    
    # Step 7: Wait for agent to settle (monitors every 10 seconds)
    print_step(7, "Waiting for AI agent to detect threshold and settle...")
    print("(Agent monitors every 10 seconds)")
    
    for i in range(15):  # Wait up to 15 seconds
        time.sleep(1)
        response = requests.get(f"{API_BASE}/vendors/deals/{deal_id}")
        deal_status = response.json()
        
        if deal_status['status'] == 'settled':
            print(f"✅ Deal settled after {i+1} seconds!")
            break
        
        if i % 5 == 0:
            print(f"  ... waiting ({i+1}s) - Status: {deal_status['status']}, Count: {deal_status['current_count']}")
    
    # Step 8: Verify settlement
    print_step(8, "Verify settlement")
    response = requests.get(f"{API_BASE}/vendors/deals/{deal_id}")
    deal_status = response.json()
    
    print(f"Final Status: {deal_status['status']}")
    print(f"Transaction Hash: {deal_status.get('transaction_hash', 'N/A')}")
    
    # Check analytics
    response = requests.get(f"{API_BASE}/vendors/deals/{deal_id}/analytics")
    analytics = response.json()
    print(f"\nAnalytics:")
    print(f"  Total Intents: {analytics['total_intents']}")
    print(f"  Committed: {analytics['committed_intents']}")
    print(f"  Total Amount: ${analytics['total_committed_amount']:.2f}")
    print(f"  Progress: {analytics['progress_percentage']:.1f}%")
    
    # Step 9: Check user intents
    print_step(9, "Check user intents status")
    for user_addr, intent_id in [
        (user1_address, intent1_id),
        (user2_address, intent2_id),
        (user3_address, intent3_id)
    ]:
        response = requests.get(f"{API_BASE}/users/intents?user_address={user_addr}")
        intents = response.json()
        for intent in intents:
            if intent['id'] == intent_id:
                print(f"  User {user_addr[:10]}...: Status = {intent['status']}")
    
    print("\n" + "="*60)
    print("TEST SCENARIO 1 COMPLETE")
    print("="*60)


def test_scenario_2():
    """
    Test Scenario 2: Deal expires → Agent refunds
    """
    print("\n" + "="*60)
    print("TEST SCENARIO 2: Expiration and Refund Test")
    print("="*60)
    
    # Create a deal with short expiration
    print_step(1, "Create deal with short expiration (for testing)")
    vendor_address = "0x9999999999999999999999999999999999999999"
    
    deal_data = {
        "vendor_address": vendor_address,
        "product_name": "Test Product (Short Expiry)",
        "original_price": 100.0,
        "discounted_price": 50.0,
        "threshold": 5,
        "expires_in_hours": 0.01  # 36 seconds
    }
    
    response = requests.post(f"{API_BASE}/vendors/deals", json=deal_data)
    deal = response.json()
    deal_id = deal["id"]
    print(f"✅ Deal created: {deal_id}")
    print(f"   Expires in: {deal_data['expires_in_hours']} hours (36 seconds)")
    
    # User joins
    print_step(2, "User joins and commits")
    user_address = "0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    
    intent_data = {
        "deal_id": deal_id,
        "user_address": user_address,
        "quantity": 1
    }
    
    response = requests.post(f"{API_BASE}/users/intents", json=intent_data)
    intent = response.json()
    intent_id = intent["id"]
    
    response = requests.post(
        f"{API_BASE}/users/intents/{intent_id}/commit",
        json={"commitment_transaction_hash": "0x" + "d" * 64}
    )
    print("✅ User joined and committed")
    
    # Wait for expiration
    print_step(3, "Waiting for deal to expire and agent to refund...")
    print("(Agent monitors every 10 seconds, deal expires in ~36 seconds)")
    
    for i in range(50):  # Wait up to 50 seconds
        time.sleep(1)
        response = requests.get(f"{API_BASE}/vendors/deals/{deal_id}")
        deal_status = response.json()
        
        if deal_status['status'] == 'expired':
            print(f"✅ Deal expired after {i+1} seconds!")
            break
        
        if i % 5 == 0:
            print(f"  ... waiting ({i+1}s) - Status: {deal_status['status']}")
    
    # Verify refund
    print_step(4, "Verify refund")
    response = requests.get(f"{API_BASE}/users/intents/{intent_id}")
    intent_status = response.json()
    print(f"Intent Status: {intent_status['status']}")
    
    print("\n" + "="*60)
    print("TEST SCENARIO 2 COMPLETE")
    print("="*60)


if __name__ == "__main__":
    print("\n" + "="*60)
    print("GROUPBUY TEST SCENARIOS")
    print("="*60)
    print("\nMake sure the API server is running on http://localhost:8000")
    print("Press Enter to start...")
    input()
    
    try:
        test_scenario_1()
        print("\n\n")
        test_scenario_2()
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETE")
        print("="*60)
        print("\nCheck the database and logs to verify everything worked!")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API server.")
        print("   Make sure the server is running: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

