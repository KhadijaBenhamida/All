"""
Test script for JWT authentication endpoints
Tests registration, login, and protected endpoints
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_register():
    """Test user registration"""
    print("\n1. Testing User Registration...")
    url = f"{BASE_URL}/register"
    
    data = {
        "username": "testuser",
        "password": "testpassword123",
        "email": "testuser@example.com"
    }
    
    response = requests.post(url, params=data)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    
    return response.status_code == 200


def test_login():
    """Test user login and token generation"""
    print("\n2. Testing User Login...")
    url = f"{BASE_URL}/token"
    
    data = {
        "username": "testuser",
        "password": "testpassword123"
    }
    
    response = requests.post(url, data=data)
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        token_data = response.json()
        print(f"   Access Token: {token_data['access_token'][:50]}...")
        print(f"   Token Type: {token_data['token_type']}")
        return token_data['access_token']
    else:
        print(f"   Error: {response.json()}")
        return None


def test_protected_endpoint(token):
    """Test accessing protected endpoint with JWT token"""
    print("\n3. Testing Protected Endpoint...")
    url = f"{BASE_URL}/users/me"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(url, headers=headers)
    print(f"   Status: {response.status_code}")
    print(f"   User Info: {response.json()}")
    
    return response.status_code == 200


def test_without_token():
    """Test accessing protected endpoint without token"""
    print("\n4. Testing Protected Endpoint Without Token...")
    url = f"{BASE_URL}/users/me"
    
    response = requests.get(url)
    print(f"   Status: {response.status_code}")
    print(f"   Expected Error: {response.json()}")
    
    return response.status_code == 401


def test_invalid_credentials():
    """Test login with invalid credentials"""
    print("\n5. Testing Invalid Credentials...")
    url = f"{BASE_URL}/token"
    
    data = {
        "username": "testuser",
        "password": "wrongpassword"
    }
    
    response = requests.post(url, data=data)
    print(f"   Status: {response.status_code}")
    print(f"   Expected Error: {response.json()}")
    
    return response.status_code == 401


def run_all_tests():
    """Run all authentication tests"""
    print("=" * 70)
    print("JWT AUTHENTICATION TEST SUITE")
    print("=" * 70)
    
    results = []
    
    # Test 1: Register user
    try:
        results.append(("Registration", test_register()))
    except Exception as e:
        print(f"   ERROR: {e}")
        results.append(("Registration", False))
    
    # Test 2: Login
    token = None
    try:
        token = test_login()
        results.append(("Login", token is not None))
    except Exception as e:
        print(f"   ERROR: {e}")
        results.append(("Login", False))
    
    # Test 3: Protected endpoint with token
    if token:
        try:
            results.append(("Protected Endpoint", test_protected_endpoint(token)))
        except Exception as e:
            print(f"   ERROR: {e}")
            results.append(("Protected Endpoint", False))
    else:
        results.append(("Protected Endpoint", False))
    
    # Test 4: Protected endpoint without token
    try:
        results.append(("No Token Check", test_without_token()))
    except Exception as e:
        print(f"   ERROR: {e}")
        results.append(("No Token Check", False))
    
    # Test 5: Invalid credentials
    try:
        results.append(("Invalid Credentials", test_invalid_credentials()))
    except Exception as e:
        print(f"   ERROR: {e}")
        results.append(("Invalid Credentials", False))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST RESULTS SUMMARY")
    print("=" * 70)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name:.<30} {status}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    print("=" * 70)


if __name__ == "__main__":
    try:
        run_all_tests()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to API server")
        print("   Make sure the API is running: docker-compose up -d model-api")
        print("   Or run locally: uvicorn model.api:app --reload")
