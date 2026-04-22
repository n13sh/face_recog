import sys
import os
import shutil

# To run this script, execute it from the project root:
# python -m scripts.clear_all_residents

# Add parent directory to path to import backend modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
backend_dir = os.path.join(parent_dir, 'backend')
sys.path.insert(0, parent_dir)
sys.path.insert(0, backend_dir)

from backend.app import app, db
from backend.models import Resident, AccessLog
from backend.config import RESIDENTS_DIR

def clear_all_data():
    """Remove all residents and access logs"""
    with app.app_context():
        print("🗑️  Clearing all data...")
        
        # 1. Delete all access logs
        try:
            num_logs = AccessLog.query.delete()
            print(f"   - Deleted {num_logs} access logs")
        except Exception as e:
            print(f"   - Error deleting logs: {e}")
        
        # 2. Delete all residents
        try:
            num_residents = Resident.query.delete()
            print(f"   - Deleted {num_residents} residents")
        except Exception as e:
            print(f"   - Error deleting residents: {e}")
        
        db.session.commit()
        
        # 3. Clear residents directory
        if os.path.exists(RESIDENTS_DIR):
            for filename in os.listdir(RESIDENTS_DIR):
                file_path = os.path.join(RESIDENTS_DIR, filename)
                try:
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                except Exception as e:
                    print(f"   - Failed to delete {file_path}. Reason: {e}")
            print(f"   - Cleared {RESIDENTS_DIR}")
        
        print("\n✅ Database and file system cleared successfully.")

if __name__ == "__main__":
    clear_all_data()
