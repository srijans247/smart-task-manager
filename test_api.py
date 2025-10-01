"""
Simple test script to demonstrate the Smart Task Manager API functionality.
This script will work even without MongoDB running (demo mode).
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def test_api():
    """Test the API endpoints."""
    print("Testing Smart Task Manager API...")
    print("=" * 50)
    
    # Test root endpoint
    print("\n1. Testing root endpoint:")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test health endpoint
    print("\n2. Testing health endpoint:")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test users endpoint (will fail without MongoDB)
    print("\n3. Testing users endpoint:")
    try:
        response = requests.get(f"{BASE_URL}/users")
        print(f"Status: {response.status_code}")
        if response.status_code == 503:
            print("Expected: Database not available")
        else:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "=" * 50)
    print("API test completed!")
    print("\nTo enable full functionality:")
    print("1. Install and start MongoDB")
    print("2. Restart the Flask application")
    print("3. Run this test script again")

if __name__ == "__main__":
    test_api()

