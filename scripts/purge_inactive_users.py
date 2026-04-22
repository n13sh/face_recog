import sys
import os

# Add backend directory to path to allow top-level imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
backend_dir = os.path.join(parent_dir, 'backend')

# Insert backend_dir at the beginning of sys.path
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import app, db
from models import Resident, AccessLog

def purge_inactive_users():
    """Permanently delete all residents marked as inactive (is_active=0)"""
    with app.app_context():
        print("🗑️  Purging inactive residents...")
        
        # Find all inactive residents
        # Note: In SQLite boolean False is stored as 0
        inactive_residents = Resident.query.filter_by(is_active=False).all()
        
        if not inactive_residents:
            print("   ✅ No inactive residents found.")
            return

        print(f"   Found {len(inactive_residents)} inactive residents.")

        for resident in inactive_residents:
            print(f"   - Processing: {resident.name} (ID: {resident.id})")
            
            # 1. Remove associated image file
            try:
                if resident.image_path and os.path.exists(resident.image_path):
                    os.remove(resident.image_path)
                    print(f"     Deleted image: {resident.image_path}")
                elif resident.image_path:
                    print(f"     Image not found: {resident.image_path}")
            except Exception as e:
                print(f"     Error deleting image file: {e}")

            # 2. Delete access logs
            num_logs = AccessLog.query.filter_by(resident_id=resident.id).delete()
            print(f"     Deleted {num_logs} access logs")
            
            # 3. Delete resident record
            db.session.delete(resident)
        
        db.session.commit()
        print("\n✅ Purge complete. Inactive residents permanently removed.")

if __name__ == "__main__":
    purge_inactive_users()
