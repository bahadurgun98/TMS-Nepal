from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    """User model - supports multiple roles: user, provider, admin, super_admin, coordinator"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    country_code = db.Column(db.String(10), default='+977')
    phone = db.Column(db.String(20), nullable=False)
    role = db.Column(db.String(20), default='user')  # user, provider, admin, super_admin, coordinator
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    provider_profile = db.relationship('ServiceProvider', backref='user', uselist=False, lazy=True, foreign_keys='ServiceProvider.user_id')
    assistance_requests = db.relationship('AssistanceRequest', backref='user', lazy=True)
    feedbacks = db.relationship('Feedback', backref='user', lazy=True)
    insurance_applications = db.relationship('InsuranceApplication', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'country_code': self.country_code,
            'phone': self.phone,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class ServiceProvider(db.Model):
    """Service provider - mechanics, tow trucks, garages"""
    __tablename__ = 'service_providers'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    business_name = db.Column(db.String(150), nullable=False)
    service_type = db.Column(db.String(50), nullable=False)  # mechanic, tow_truck, both
    description = db.Column(db.Text, nullable=True)
    address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    service_area = db.Column(db.String(255), nullable=True)
    contact_number = db.Column(db.String(20), nullable=False)
    country_code = db.Column(db.String(10), default='+977')
    emergency_number = db.Column(db.String(20), nullable=True)
    whatsapp_number = db.Column(db.String(20), nullable=True)
    viber_number = db.Column(db.String(20), nullable=True)
    license_number = db.Column(db.String(100), nullable=True)
    
    # Approval system
    approval_status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    rejection_reason = db.Column(db.Text, nullable=True)
    
    # Ratings
    rating = db.Column(db.Float, default=0.0)
    total_reviews = db.Column(db.Integer, default=0)
    
    # Availability
    is_available = db.Column(db.Boolean, default=True)
    availability_status = db.Column(db.String(20), default='available')  # available, busy, offline
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    reviews = db.relationship('Review', backref='provider', lazy=True, cascade='all, delete-orphan')
    handled_requests = db.relationship('AssistanceRequest', backref='assigned_provider', lazy=True, foreign_keys='AssistanceRequest.provider_id')
    approver = db.relationship('User', foreign_keys=[approved_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'business_name': self.business_name,
            'service_type': self.service_type,
            'description': self.description,
            'address': self.address,
            'city': self.city,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'service_area': self.service_area,
            'contact_number': self.contact_number,
            'country_code': self.country_code,
            'emergency_number': self.emergency_number,
            'whatsapp_number': self.whatsapp_number,
            'viber_number': self.viber_number,
            'approval_status': self.approval_status,
            'rating': self.rating,
            'total_reviews': self.total_reviews,
            'is_available': self.is_available,
            'availability_status': self.availability_status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Review(db.Model):
    """Reviews for service providers"""
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('service_providers.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    reviewer = db.relationship('User', backref='reviews_given')
    
    def to_dict(self):
        return {
            'id': self.id,
            'provider_id': self.provider_id,
            'user_id': self.user_id,
            'rating': self.rating,
            'comment': self.comment,
            'reviewer_name': self.reviewer.full_name if self.reviewer else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class AssistanceRequest(db.Model):
    """SOS / Emergency assistance requests"""
    __tablename__ = 'assistance_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    country_code = db.Column(db.String(10), default='+977')
    phone = db.Column(db.String(20), nullable=False)
    service_type = db.Column(db.String(50), nullable=False)  # mechanic, tow_truck, both
    description = db.Column(db.Text, nullable=True)
    location_address = db.Column(db.String(255), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    vehicle_type = db.Column(db.String(50), nullable=True)
    vehicle_details = db.Column(db.String(255), nullable=True)
    
    # Status tracking
    status = db.Column(db.String(20), default='pending')  # pending, accepted, in_progress, completed, cancelled
    provider_id = db.Column(db.Integer, db.ForeignKey('service_providers.id', ondelete='SET NULL'), nullable=True)
    accepted_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        # Safely access assigned_provider relationship
        provider_name = None
        if self.provider_id and self.assigned_provider:
            provider_name = self.assigned_provider.business_name
        
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'country_code': self.country_code,
            'phone': self.phone,
            'service_type': self.service_type,
            'description': self.description,
            'location_address': self.location_address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'vehicle_type': self.vehicle_type,
            'vehicle_details': self.vehicle_details,
            'status': self.status,
            'provider_id': self.provider_id,
            'provider_name': provider_name,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class InsurancePartner(db.Model):
    """Insurance company partners"""
    __tablename__ = 'insurance_partners'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    logo_url = db.Column(db.String(255))
    description = db.Column(db.Text)
    website = db.Column(db.String(255))
    contact_email = db.Column(db.String(120))
    contact_phone = db.Column(db.String(20))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    plans = db.relationship('InsurancePlan', backref='partner', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'logo_url': self.logo_url,
            'description': self.description,
            'website': self.website,
            'contact_email': self.contact_email,
            'contact_phone': self.contact_phone,
            'is_active': self.is_active
        }


class InsurancePlan(db.Model):
    """Insurance plans offered by partners"""
    __tablename__ = 'insurance_plans'
    
    id = db.Column(db.Integer, primary_key=True)
    partner_id = db.Column(db.Integer, db.ForeignKey('insurance_partners.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    plan_type = db.Column(db.String(50), nullable=False)  # third_party, comprehensive
    description = db.Column(db.Text)
    coverage_details = db.Column(db.Text)
    base_premium = db.Column(db.Float)
    vehicle_types = db.Column(db.String(255))  # comma-separated: car, motorcycle, truck
    is_active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'partner_id': self.partner_id,
            'partner_name': self.partner.name if self.partner else None,
            'name': self.name,
            'plan_type': self.plan_type,
            'description': self.description,
            'coverage_details': self.coverage_details,
            'base_premium': self.base_premium,
            'vehicle_types': self.vehicle_types.split(',') if self.vehicle_types else []
        }


class InsuranceApplication(db.Model):
    """User insurance applications"""
    __tablename__ = 'insurance_applications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey('insurance_plans.id'), nullable=False)
    
    # Vehicle details
    vehicle_type = db.Column(db.String(50), nullable=False)
    vehicle_make = db.Column(db.String(100))
    vehicle_model = db.Column(db.String(100))
    vehicle_year = db.Column(db.Integer)
    registration_number = db.Column(db.String(50))
    engine_number = db.Column(db.String(100))
    chassis_number = db.Column(db.String(100))
    
    # Owner details
    owner_name = db.Column(db.String(120), nullable=False)
    owner_phone = db.Column(db.String(20), nullable=False)
    owner_email = db.Column(db.String(120))
    owner_address = db.Column(db.String(255))
    
    # Documents
    bluebook_url = db.Column(db.String(255))
    license_url = db.Column(db.String(255))
    
    # Status
    status = db.Column(db.String(20), default='pending')  # pending, under_review, approved, rejected
    premium_amount = db.Column(db.Float)
    notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    plan = db.relationship('InsurancePlan', backref='applications')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'plan_id': self.plan_id,
            'plan_name': self.plan.name if self.plan else None,
            'partner_name': self.plan.partner.name if self.plan and self.plan.partner else None,
            'vehicle_type': self.vehicle_type,
            'vehicle_make': self.vehicle_make,
            'vehicle_model': self.vehicle_model,
            'registration_number': self.registration_number,
            'status': self.status,
            'premium_amount': self.premium_amount,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Advertisement(db.Model):
    """Advertisements managed by admin"""
    __tablename__ = 'advertisements'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    image_url = db.Column(db.String(255))
    link_url = db.Column(db.String(500))
    description = db.Column(db.Text)
    placement = db.Column(db.String(50), default='banner')  # banner, sidebar, popup
    is_external = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    click_count = db.Column(db.Integer, default=0)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    creator = db.relationship('User', backref='created_ads')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'image_url': self.image_url,
            'link_url': self.link_url,
            'description': self.description,
            'placement': self.placement,
            'is_external': self.is_external,
            'is_active': self.is_active,
            'click_count': self.click_count,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None
        }


class SystemMessage(db.Model):
    """System-wide announcements and messages"""
    __tablename__ = 'system_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(50), default='info')  # info, warning, maintenance, announcement
    is_active = db.Column(db.Boolean, default=True)
    show_as_banner = db.Column(db.Boolean, default=False)
    show_as_popup = db.Column(db.Boolean, default=False)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    creator = db.relationship('User', backref='system_messages')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'message_type': self.message_type,
            'is_active': self.is_active,
            'show_as_banner': self.show_as_banner,
            'show_as_popup': self.show_as_popup,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None
        }


class Feedback(db.Model):
    """User feedback and ratings for the platform"""
    __tablename__ = 'feedbacks'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    name = db.Column(db.String(100))
    email = db.Column(db.String(120))
    rating = db.Column(db.Integer)  # 1-5
    feedback_type = db.Column(db.String(50), default='general')  # general, suggestion, complaint, praise
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name or (self.user.full_name if self.user else 'Anonymous'),
            'email': self.email,
            'rating': self.rating,
            'feedback_type': self.feedback_type,
            'message': self.message,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class ChatMessage(db.Model):
    """Live chat messages"""
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), nullable=False)
    sender_type = db.Column(db.String(20), default='user')  # user, admin, system
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    sender = db.relationship('User', backref='chat_messages')
    
    def to_dict(self):
        return {
            'id': self.id,
            'session_id': self.session_id,
            'sender_type': self.sender_type,
            'sender_id': self.sender_id,
            'sender_name': self.sender.full_name if self.sender else 'Guest',
            'message': self.message,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
