from flask import Flask, render_template, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import config
from models import db, User, InsurancePartner, InsurancePlan, Advertisement, SystemMessage, ServiceProvider, AssistanceRequest
import os
from datetime import datetime


def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    CORS(app)
    jwt = JWTManager(app)
    
    # Create upload directories
    upload_dirs = [
        os.path.join(app.root_path, 'static', 'uploads'),
        os.path.join(app.root_path, 'static', 'uploads', 'documents')
    ]
    for upload_dir in upload_dirs:
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
    
    # JWT error handlers
    @jwt.unauthorized_loader
    def unauthorized_callback(callback):
        return jsonify({'error': 'Missing authorization header'}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(callback):
        return jsonify({'error': 'Invalid token'}), 422
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired'}), 401
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.providers import providers_bp
    from routes.admin import admin_bp
    from routes.insurance import insurance_bp
    from routes.assistance import assistance_bp
    from routes.feedback import feedback_bp
    from routes.chat import chat_bp
    from routes.public import public_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(providers_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(insurance_bp)
    app.register_blueprint(assistance_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(public_bp)
    
    # Create database tables and seed data
    with app.app_context():
        db.create_all()
        seed_data()
    
    # Frontend routes
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/login')
    def login_page():
        return render_template('login.html')
    
    @app.route('/register')
    def register_page():
        return render_template('register.html')
    
    @app.route('/provider/login')
    def provider_login_page():
        return render_template('provider_login.html')
    
    @app.route('/provider/register')
    def provider_register_page():
        return render_template('provider_register.html')
    
    @app.route('/dashboard')
    def dashboard_page():
        return render_template('dashboard.html')
    
    @app.route('/provider/dashboard')
    def provider_dashboard_page():
        return render_template('provider_dashboard.html')
    
    @app.route('/provider/requests')
    def provider_requests_page():
        return render_template('provider_requests.html')
    
    @app.route('/provider/profile')
    def provider_profile_page():
        return render_template('provider_profile.html')
    
    @app.route('/admin/dashboard')
    def admin_dashboard_page():
        return render_template('admin_dashboard.html')
    
    @app.route('/providers')
    def providers_page():
        return render_template('providers.html')
    
    @app.route('/insurance')
    def insurance_page():
        return render_template('insurance.html')
    
    @app.route('/sos')
    def sos_page():
        return render_template('sos.html')
    
    @app.route('/feedback')
    def feedback_page():
        return render_template('feedback.html')
    
    @app.route('/location')
    def location_page():
        return render_template('location.html')
    
    return app


def seed_data():
    """Seed initial data"""
    # Create super admin if not exists
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = User(
            username='admin',
            email='admin@tmsnepal.com',
            full_name='Super Administrator',
            phone='9800000000',
            role='super_admin'
        )
        admin_user.set_password('admin123')
        db.session.add(admin_user)
        db.session.flush()
        print("[OK] Super admin created (admin / admin123)")

    # Create a regular user
    regular_user = User.query.filter_by(username='testuser').first()
    if not regular_user:
        regular_user = User(
            username='testuser',
            email='user@example.com',
            full_name='Test User',
            phone='9811111111',
            role='user'
        )
        regular_user.set_password('password')
        db.session.add(regular_user)
        db.session.flush()
        print("[OK] Regular user created (testuser / password)")

    # Create a coordinator user
    coordinator_user = User.query.filter_by(username='coordinator').first()
    if not coordinator_user:
        coordinator_user = User(
            username='coordinator',
            email='coordinator@tmsnepal.com',
            full_name='Service Coordinator',
            phone='9822222222',
            role='coordinator'
        )
        coordinator_user.set_password('coordinator123')
        db.session.add(coordinator_user)
        db.session.flush()
        print("[OK] Coordinator user created (coordinator / coordinator123)")

    # Create sample insurance partners if none exist
    if InsurancePartner.query.count() == 0:
        partners = [
            {
                'name': 'Nepal Insurance Company',
                'description': 'Leading insurance provider in Nepal with comprehensive vehicle coverage.',
                'website': 'https://nepalinsurance.com.np',
                'contact_email': 'info@nepalinsurance.com.np',
                'contact_phone': '9801234567'
            },
            {
                'name': 'Himalayan General Insurance',
                'description': 'Trusted insurance partner for all your vehicle needs.',
                'website': 'https://hgiinsurance.com.np',
                'contact_email': 'contact@hgi.com.np',
                'contact_phone': '9807654321'
            },
            {
                'name': 'Sagarmatha Insurance',
                'description': 'Affordable and reliable vehicle insurance solutions.',
                'website': 'https://sagarmathainsurance.com.np',
                'contact_email': 'info@sagarmatha.com.np',
                'contact_phone': '9809876543'
            }
        ]
        
        for p_data in partners:
            partner = InsurancePartner(**p_data)
            db.session.add(partner)
        
        db.session.flush()  # Get IDs
        
        # Add sample plans
        plans = [
            {
                'partner_id': 1,
                'name': 'Third Party Basic',
                'plan_type': 'third_party',
                'description': 'Basic third party liability coverage',
                'coverage_details': 'Covers third party property damage and bodily injury',
                'base_premium': 3000,
                'vehicle_types': 'motorcycle,car,suv'
            },
            {
                'partner_id': 1,
                'name': 'Comprehensive Premium',
                'plan_type': 'comprehensive',
                'description': 'Full coverage including own damage',
                'coverage_details': 'Third party + Own damage + Theft + Fire + Natural disasters',
                'base_premium': 15000,
                'vehicle_types': 'car,suv,truck'
            },
            {
                'partner_id': 2,
                'name': 'Third Party Standard',
                'plan_type': 'third_party',
                'description': 'Standard third party protection',
                'coverage_details': 'Third party liability coverage as per Nepal Motor Vehicles Act',
                'base_premium': 2800,
                'vehicle_types': 'motorcycle,car,suv,truck'
            },
            {
                'partner_id': 2,
                'name': 'Full Protection',
                'plan_type': 'comprehensive',
                'description': 'Complete vehicle protection',
                'coverage_details': 'All risks coverage with roadside assistance',
                'base_premium': 18000,
                'vehicle_types': 'car,suv'
            },
            {
                'partner_id': 3,
                'name': 'Budget Third Party',
                'plan_type': 'third_party',
                'description': 'Affordable third party coverage',
                'coverage_details': 'Essential third party liability protection',
                'base_premium': 2500,
                'vehicle_types': 'motorcycle,car'
            }
        ]
        
        for pl_data in plans:
            plan = InsurancePlan(**pl_data)
            db.session.add(plan)
        
        print("[OK] Sample insurance partners and plans created")

    # Create sample advertisements if none exist
    if Advertisement.query.count() == 0:
        ads = [
            {
                'title': 'Get 10% off on your next service!',
                'image_url': 'https://via.placeholder.com/300x150?text=Ad+1',
                'link_url': '/providers',
                'description': 'Find the best service providers near you.',
                'placement': 'popup',
                'is_external': False,
                'is_active': True,
                'start_date': datetime.utcnow(),
                'end_date': datetime(2026, 12, 31)
            },
            {
                'title': 'Need Roadside Assistance?',
                'image_url': 'https://via.placeholder.com/300x150?text=Ad+2',
                'link_url': '/sos',
                'description': 'Quick and reliable help when you need it most.',
                'placement': 'banner',
                'is_external': False,
                'is_active': True,
                'start_date': datetime.utcnow(),
                'end_date': datetime(2026, 12, 31)
            }
        ]
        for ad_data in ads:
            ad = Advertisement(**ad_data)
            db.session.add(ad)
        print("[OK] Sample advertisements created")

    # Create sample system messages if none exist
    if SystemMessage.query.count() == 0:
        messages = [
            {
                'title': 'Welcome to TMS Nepal!',
                'message': 'We are here to provide you with the best roadside assistance and vehicle insurance services.',
                'message_type': 'info',
                'is_active': True,
                'show_as_banner': False,
                'show_as_popup': True,
                'start_date': datetime.utcnow(),
                'end_date': datetime(2026, 12, 31)
            },
            {
                'title': 'Maintenance Alert',
                'message': 'Scheduled maintenance on Dec 25th, 2025 from 2 AM to 4 AM NST. Services may be temporarily interrupted.',
                'message_type': 'warning',
                'is_active': True,
                'show_as_banner': True,
                'show_as_popup': False,
                'start_date': datetime.utcnow(),
                'end_date': datetime(2025, 12, 25, 4, 0, 0) # Ends Dec 25th, 4 AM
            }
        ]
        for msg_data in messages:
            msg = SystemMessage(**msg_data)
            db.session.add(msg)
        print("[OK] Sample system messages created")

    # Create sample service providers
    if ServiceProvider.query.count() == 0:
        provider1 = ServiceProvider(
            user_id=regular_user.id, # Assign to regular_user for now, or create a dedicated provider user
            business_name='Kathmandu Mechanics',
            service_type='mechanic',
            description='Experienced mechanics for all vehicle types.',
            address='New Baneshwor',
            city='Kathmandu',
            latitude=27.700769,
            longitude=85.300140,
            contact_number='9841000000',
            country_code='+977',
            approval_status='approved',
            approved_by=admin_user.id,
            approved_at=datetime.utcnow(),
            rating=4.5,
            total_reviews=10,
            is_available=True
        )
        provider2 = ServiceProvider(
            user_id=admin_user.id, # Assign to admin_user for now
            business_name='Nepal Towing Service',
            service_type='tow_truck',
            description='24/7 towing service across Nepal.',
            address='Ring Road, Balkhu',
            city='Kathmandu',
            latitude=27.697022,
            longitude=85.284883,
            contact_number='9851000000',
            country_code='+977',
            approval_status='pending',
            is_available=True
        )
        db.session.add(provider1)
        db.session.add(provider2)
        db.session.flush()
        print("[OK] Sample service providers created")

    # Create sample assistance requests
    if AssistanceRequest.query.count() == 0:
        request1 = AssistanceRequest(
            user_id=regular_user.id,
            name=regular_user.full_name,
            country_code=regular_user.country_code,
            phone=regular_user.phone,
            service_type='mechanic',
            description='Flat tire on the highway.',
            location_address='Prithvi Highway, near Mugling',
            latitude=27.9103,
            longitude=84.5828,
            vehicle_type='car',
            vehicle_details='Suzuki Swift, Plate Ba 12 Cha 3456',
            status='pending'
        )
        request2 = AssistanceRequest(
            user_id=regular_user.id,
            name=regular_user.full_name,
            country_code=regular_user.country_code,
            phone=regular_user.phone,
            service_type='tow_truck',
            description='Engine breakdown, need a tow to garage.',
            location_address='Araniko Highway, Koteshwor',
            latitude=27.6710,
            longitude=85.3533,
            vehicle_type='car',
            vehicle_details='Toyota Corolla, Plate Bagmati 01-2-345',
            status='completed',
            provider_id=provider1.id,
            accepted_at=datetime.utcnow(),
            completed_at=datetime.utcnow()
        )
        db.session.add(request1)
        db.session.add(request2)
        print("[OK] Sample assistance requests created")
    
    db.session.commit()


if __name__ == '__main__':
    app = create_app()
    print("=" * 60)
    print("  TMS Nepal v2 - Transportation Management System")
    print("=" * 60)
    print("  Server: http://localhost:5000")
    print("  Admin:  admin / admin123")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
