"""
Test script for Vendor API endpoints
This demonstrates how to:
1. Login as a vendor using vendor ID
2. Get vendor dashboard statistics
3. Get orders and pending orders
4. Use chatbot with vendor context
"""

import requests
import json

# API base URL
BASE_URL = "http://localhost:5000"

def test_vendor_login():
    """Test vendor login"""
    print("\n=== Testing Vendor Login ===")
    
    # Replace with actual vendor ID from your database
    vendor_id = "your-vendor-id"  # This should match your vendor's ID in MongoDB
    
    response = requests.post(
        f"{BASE_URL}/api/vendor/login",
        json={"vendor_id": vendor_id}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        return response.json()['session_token']
    return None

def test_vendor_dashboard(session_token):
    """Test getting vendor dashboard"""
    print("\n=== Testing Vendor Dashboard ===")
    
    headers = {"X-Session-Token": session_token}
    response = requests.get(f"{BASE_URL}/api/vendor/dashboard", headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_vendor_orders(session_token):
    """Test getting all orders"""
    print("\n=== Testing Vendor Orders ===")
    
    headers = {"X-Session-Token": session_token}
    response = requests.get(f"{BASE_URL}/api/vendor/orders", headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_pending_orders(session_token):
    """Test getting pending orders"""
    print("\n=== Testing Pending Orders ===")
    
    headers = {"X-Session-Token": session_token}
    response = requests.get(f"{BASE_URL}/api/vendor/orders/pending", headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_chat_with_vendor_context(session_token):
    """Test chat with vendor context"""
    print("\n=== Testing Chat with Vendor Context ===")
    
    headers = {"X-Session-Token": session_token}
    
    response = requests.post(
        f"{BASE_URL}/api/chat",
        headers=headers,
        json={
            "question": "What are my pending orders?",
            "session_id": "vendor_session"
        }
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_chat_without_vendor():
    """Test regular chat without vendor context"""
    print("\n=== Testing Regular Chat (No Vendor) ===")
    
    response = requests.post(
        f"{BASE_URL}/api/chat",
        json={
            "question": "Tell me about catering services in Bangalore",
            "session_id": "public_session"
        }
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_vendor_logout(session_token):
    """Test vendor logout"""
    print("\n=== Testing Vendor Logout ===")
    
    response = requests.post(
        f"{BASE_URL}/api/vendor/logout",
        json={"session_token": session_token}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    print("=" * 60)
    print("VENDOR API TEST SCRIPT")
    print("=" * 60)
    
    # Step 1: Test vendor login
    session_token = test_vendor_login()
    
    if session_token:
        # Step 2: Test vendor dashboard
        test_vendor_dashboard(session_token)
        
        # Step 3: Test getting all orders
        test_vendor_orders(session_token)
        
        # Step 4: Test getting pending orders
        test_pending_orders(session_token)
        
        # Step 5: Test chat with vendor context
        test_chat_with_vendor_context(session_token)
        
        # Step 6: Test logout
        test_vendor_logout(session_token)
    
    # Step 7: Test regular chat (public access)
    test_chat_without_vendor()
    
    print("\n" + "=" * 60)
    print("TESTING COMPLETE")
    print("=" * 60)
