import requests
import json
import sys

BASE_URL = 'http://localhost:5000'

def test_admin_api():
    print(f"Testing API at {BASE_URL}...")
    
    # 1. Login
    print("\n1. Logging in as admin...")
    try:
        resp = requests.post(f'{BASE_URL}/api/auth/login', json={
            'username': 'admin',
            'password': 'admin123'
        })
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to server. Is it running?")
        sys.exit(1)
        
    if resp.status_code != 200:
        print(f"Login failed: {resp.status_code} {resp.text}")
        sys.exit(1)
        
    token = resp.json()['access_token']
    print("Login successful. Token received.")
    
    headers = {'Authorization': f'Bearer {token}'}
    
    # 2. Get Users
    print("\n2. Fetching /api/admin/all-users...")
    resp = requests.get(f'{BASE_URL}/api/admin/all-users', headers=headers)
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        users = resp.json().get('users', [])
        print(f"Success! Found {len(users)} users.")
        print("First user sample:", users[0] if users else "None")
    else:
        print("FAILED:", resp.text)

    # 3. Get Stats
    print("\n3. Fetching /api/admin/stats...")
    resp = requests.get(f'{BASE_URL}/api/admin/stats', headers=headers)
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        print("Stats:", resp.json())
    else:
        print("FAILED:", resp.text)
        
    # 4. Get Providers
    print("\n4. Fetching /api/admin/providers...")
    resp = requests.get(f'{BASE_URL}/api/admin/providers', headers=headers)
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        providers = resp.json().get('providers', [])
        print(f"Success! Found {len(providers)} providers.")
    else:
        print("FAILED:", resp.text)

if __name__ == '__main__':
    test_admin_api()
