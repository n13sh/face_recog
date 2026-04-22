
import sys
import os

# Ensure backend directory is in path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from backend.app import app, db
from backend.models import User

def check_users():
    with app.app_context():
        users = User.query.all()
        print(f"Found {len(users)} users.")
        for u in users:
            print(f"User: {u.username}, ID: {u.id}, Hash: {u.password_hash[:10]}...")
            
            # Test password
            try:
                is_valid = u.check_password('admin123')
                print(f"  Password 'admin123' valid? {is_valid}")
            except Exception as e:
                print(f"  Password check error: {e}")

        if not users:
            print("No users found! Creating admin...")
            admin = User(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Admin created.")

if __name__ == "__main__":
    check_users()
