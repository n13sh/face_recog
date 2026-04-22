import requests
import os
import sys

# Create a dummy image for testing
def create_dummy_image(filename):
    from PIL import Image
    import numpy as np
    
    # Create an image with random data (won't have a face, should error with "No face detected")
    # improved: try to create a blank white image
    img = Image.new('RGB', (100, 100), color='white')
    img.save(filename)
    return filename

def test_add_resident():
    url = "http://localhost:5000/api/residents"
    
    # Create a dummy image
    img_name = "test_resident_image.jpg"
    create_dummy_image(img_name)
    
    # Login first to get session (if needed, but code says @login_required)
    # We need to simulate login or disable login_required for testing?
    # Actually, let's try to login as admin first
    
    session = requests.Session()
    login_url = "http://localhost:5000/login"
    try:
        # Assuming default credentials from init_db.py
        login_data = {'username': 'admin', 'password': 'admin123'}
        r = session.post(login_url, data=login_data)
        if r.url == "http://localhost:5000/admin":
            print("Login successful")
        else:
            print(f"Login might have failed. Current URL: {r.url}")
            # If default admin doesn't exist, we might fail here
    except Exception as e:
        print(f"Server connection failed: {e}")
        return

    # Now try to add resident
    try:
        files = {'image': open(img_name, 'rb')}
        data = {'name': 'Test User', 'mobile': '1234567890'}
        
        print("Sending add resident request...")
        response = session.post(url, files=files, data=data)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
    except Exception as e:
        print(f"Request failed: {e}")
    finally:
        files['image'].close()
        if os.path.exists(img_name):
            os.remove(img_name)

if __name__ == "__main__":
    # Ensure pillow is installed for test script
    try:
        import PIL
    except ImportError:
        print("Installing Pillow for test script...")
        os.system(f"{sys.executable} -m pip install Pillow")
        
    test_add_resident()
