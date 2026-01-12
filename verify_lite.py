import urllib.request
import json
import urllib.parse

def login_and_verify():
    base_url = "http://localhost:5000"
    
    # 1. Login
    login_data = json.dumps({"username": "admin", "password": "admin123"}).encode('utf-8')
    req = urllib.request.Request(f"{base_url}/api/auth/login", data=login_data, headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            token = data.get('access_token')
            print("Login successful. Token obtained.")
    except Exception as e:
        print(f"Login failed: {e}")
        return

    # 2. Verify all-users
    req = urllib.request.Request(f"{base_url}/api/admin/all-users", headers={
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    })
    
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            user_count = len(data.get('users', []))
            print(f"Verified /api/admin/all-users: Found {user_count} users.")
            print("Backend is fully functional.")
    except Exception as e:
        print(f"API verification failed: {e}")

if __name__ == "__main__":
    login_and_verify()
