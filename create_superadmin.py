import os
from app import create_app
from models import db, User
from werkzeug.security import generate_password_hash  # pyright: ignore[reportMissingImports]

# Define the username and the NEW, SIMPLE password
username = 'superadmin'
new_password = 'password123'  # <--- IMPORTANT: CHANGE THIS PASSWORD TO A STRONG ONE!
email = 'superadmin@example.com'
full_name = 'Super Admin'
phone = '1234567890'
role = 'super_admin'

app = create_app()

with app.app_context():
    user = User.query.filter_by(username=username).first()

    if user:
        # User exists, update password
        user.set_password(new_password)
        db.session.commit()
        print(f"Password for existing user '{username}' changed successfully to '{new_password}'.")
    else:
        # User does not exist, create new
        super_admin_user = User(
            username=username,
            email=email,
            full_name=full_name,
            phone=phone,
            role=role,
            is_active=True
        )
        super_admin_user.set_password(new_password)
        db.session.add(super_admin_user)
        db.session.commit()
        print(f"New super admin user '{username}' created successfully with password '{new_password}'.")
