"""
Database initialization script
Run this to set up the database and load initial resident data
"""
import os
import sys

# Add parent directory and backend directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend'))

from backend.app import app, db
from backend.models import Resident, User
from backend.config import RESIDENTS_DIR
try:
    import face_recognition
except ImportError:
    print("⚠️ Warning: face_recognition library not found. Using Mock Implementation.")
    import backend.mock_face_recognition as face_recognition


def init_database():
    """Initialize database and create tables"""
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("✓ Database tables created")
        
        # Create default admin user
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✓ Default admin account created (admin/admin123)")
        else:
            print("✓ Admin account already exists")


def load_residents_from_folder():
    """Load resident images from the residents folder and create database entries"""
    with app.app_context():
        if not os.path.exists(RESIDENTS_DIR):
            print(f"✗ Residents directory not found: {RESIDENTS_DIR}")
            return
        
        image_files = [f for f in os.listdir(RESIDENTS_DIR) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if not image_files:
            print(f"ℹ No resident images found in {RESIDENTS_DIR}")
            print("  Add resident photos to this folder and run this script again")
            return
        
        print(f"\nFound {len(image_files)} image(s). Processing...")
        
        for image_file in image_files:
            # Extract name from filename (e.g., "john_doe.jpg" -> "John Doe")
            name = os.path.splitext(image_file)[0].replace('_', ' ').title()
            
            # Check if resident already exists
            existing = Resident.query.filter_by(name=name).first()
            if existing:
                print(f"  ⊘ {name} - Already exists, skipping")
                continue
            
            # Load image and generate encoding
            image_path = os.path.join(RESIDENTS_DIR, image_file)
            try:
                print(f"  Processing {name}...", end=' ')
                
                image = face_recognition.load_image_file(image_path)
                face_encodings = face_recognition.face_encodings(image)
                
                if len(face_encodings) == 0:
                    print("✗ No face detected")
                    continue
                
                if len(face_encodings) > 1:
                    print("✗ Multiple faces detected")
                    continue
                
                # Create resident record
                resident = Resident(
                    name=name,
                    image_path=image_path
                )
                resident.set_face_encoding(face_encodings[0])
                
                db.session.add(resident)
                db.session.commit()
                
                print("✓ Added successfully")
                
            except Exception as e:
                print(f"✗ Error: {e}")
                continue
        
        print(f"\n✓ Database initialization complete")
        print(f"  Total residents: {Resident.query.count()}")


if __name__ == '__main__':
    print("="*60)
    print("Smart Apartment Access Control - Database Initialization")
    print("="*60)
    
    init_database()
    load_residents_from_folder()
    
    print("\n" + "="*60)
    print("Next steps:")
    print("1. Add resident photos to: " + RESIDENTS_DIR)
    print("2. Run this script again to load new residents")
    print("3. Start the server: python backend/app.py")
    print("="*60)
