import requests
import os
import sys
import sqlite3

# Add parent directory to path to import backend modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from backend.config import DATABASE_PATH

def check_db_for_resident(name):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, is_active FROM residents WHERE name=?", (name,))
    row = cursor.fetchone()
    conn.close()
    return row

def test_delete_lifecycle():
    # 1. Add a resident
    print("\n1. Adding Resident 'Delete Test User'...")
    
    # Create dummy image
    img_name = "test_delete.jpg"
    from PIL import Image
    img = Image.new('RGB', (100, 100), color='white')
    img.save(img_name)
    
    session = requests.Session()
    login_url = "http://localhost:5000/login"
    api_url = "http://localhost:5000/api/residents"
    
    try:
        # Login
        session.post(login_url, data={'username': 'admin', 'password': 'admin123'})
        
        # Add
        files = {'image': open(img_name, 'rb')}
        data = {'name': 'Delete Test User', 'mobile': '0000000000'}
        r = session.post(api_url, files=files, data=data)
        print(f"   Add Response: {r.status_code}")
        
        if r.status_code != 201:
            print(f"   Failed to add user: {r.text}")
            # If failed (e.g. no face detected), we might need to assume user exists or skip
            # But let's check DB anyway
    except Exception as e:
        print(f"   Error: {e}")
    finally:
        # Ensure file is closed
        if 'files' in locals() and 'image' in files:
            files['image'].close()
            
        if os.path.exists(img_name):
            try:
                os.remove(img_name)
            except Exception as e:
                print(f"   Warning: Could not delete temp image: {e}")
            
    # Check DB
    row = check_db_for_resident('Delete Test User')
    if not row:
        print("   ❌ Resident NOT found in DB after add (maybe face detection failed?)")
        # Try to find ANY resident to delete
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM residents LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        if not row:
            print("   ❌ No residents in DB at all. Cannot test delete.")
            return
        print(f"   ℹ️ Using existing resident: {row[1]} (ID: {row[0]})")
    else:
        print(f"   ✅ Resident found in DB: ID={row[0]}, Active={row[2]}")

    resident_id = row[0]
    resident_name = row[1]

    # 2. Delete the resident
    print(f"\n2. Deleting Resident '{resident_name}' (ID: {resident_id})...")
    del_url = f"http://localhost:5000/api/residents/{resident_id}"
    
    try:
        r = session.delete(del_url)
        print(f"   Delete Response: {r.status_code}")
        print(f"   Response Text: {r.text}")
    except Exception as e:
        print(f"   Error: {e}")

    # 3. Verify DB
    print("\n3. Verifying Database Status...")
    row = check_db_for_resident(resident_name)
    if row:
        print(f"   ❌ Resident STILL EXISTS in DB: {row}")
        if row[2] == 0:
            print("   ⚠️ User is marked as INACTIVE (Soft Delete). Hard delete failed.")
        else:
            print("   ⚠️ User is still ACTIVE. Delete failed completely.")
    else:
        print("   ✅ Resident is GONE from DB. Hard delete successful.")

if __name__ == "__main__":
    test_delete_lifecycle()
