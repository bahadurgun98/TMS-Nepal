import urllib.request
import json
import urllib.parse
from app import create_app, db
from models import User, ServiceProvider, AssistanceRequest

def reproduce():
    app = create_app()
    base_url = "http://localhost:5000"
    
    with app.app_context():
        # 1. Setup Data
        # Ensure we have a provider
        provider_user = User.query.filter_by(username='provider_test').first()
        if not provider_user:
            provider_user = User(username='provider_test', email='p@test.com', full_name='Test Provider', phone='9800000001', role='provider')
            provider_user.set_password('password')
            db.session.add(provider_user)
            db.session.flush()
            
            provider = ServiceProvider(user_id=provider_user.id, business_name='Test Garage', service_type='both', city='Ktm', address='Test Address', contact_number='9800000001', approval_status='approved')
            db.session.add(provider)
            db.session.commit()
            print("Created test provider")
        else:
            provider = ServiceProvider.query.filter_by(user_id=provider_user.id).first()
            if provider.approval_status != 'approved':
                provider.approval_status = 'approved'
                db.session.commit()

        # Ensure we have a requester user
        requester = User.query.filter_by(username='requester_test').first()
        if not requester:
            requester = User(username='requester_test', email='r@test.com', full_name='Test Requester', phone='9841000000', role='user')
            requester.set_password('password')
            db.session.add(requester)
            db.session.commit()
            print("Created requester user")

        # Ensure we have a pending request
        req = AssistanceRequest.query.filter_by(name='Test Requester').first()
        if not req:
            req = AssistanceRequest(user_id=requester.id, name='Test Requester', phone='9841000000', service_type='mechanic', status='pending', location_address='Thamel')
            db.session.add(req)
            db.session.commit()
            print(f"Created test request ID: {req.id}")
        else:
            if req.status != 'pending':
                req.status = 'pending'
                req.provider_id = None
                db.session.commit()
            print(f"Using existing request ID: {req.id}")

        req_id = req.id

    # 2. Login as provider
    login_data = json.dumps({"username": "provider_test", "password": "password"}).encode('utf-8')
    req = urllib.request.Request(f"{base_url}/api/auth/login", data=login_data, headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            token = data.get('access_token')
            print("Login successful")
    except Exception as e:
        print(f"Login failed: {e}")
        return

    # 3. Try to Accept Request
    print(f"Attempting to accept request {req_id}...")
    req = urllib.request.Request(f"{base_url}/api/assistance/requests/{req_id}/accept", method='POST', headers={
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    })
    
    try:
        with urllib.request.urlopen(req) as response:
            print(f"Status: {response.status}")
            print(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        print(f"HTTP Error {e.code}")
        print(e.read().decode('utf-8'))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    reproduce()
