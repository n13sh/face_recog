import requests
import os
import sys

def test_add_real_face():
    # 1. Download a known face image (Obama) from the face_recognition repo
    img_url = "https://raw.githubusercontent.com/ageitgey/face_recognition/master/examples/obama.jpg"
    img_name = "test_obama.jpg"
    
    print(f"Downloading test image from {img_url}...")
    try:
        r = requests.get(img_url)
        if r.status_code == 200:
            with open(img_name, 'wb') as f:
                f.write(r.content)
            print("Download successful.")
        else:
            print(f"Failed to download image. Status: {r.status_code}")
            return
    except Exception as e:
        print(f"Download failed: {e}")
        return

    # 2. Login
    session = requests.Session()
    login_url = "http://localhost:5000/login"
    try:
        login_data = {'username': 'admin', 'password': 'admin123'}
        session.post(login_url, data=login_data)
        print("Logged in as admin.")
    except Exception as e:
        print(f"Login failed: {e}")
        return

    # 3. Add Resident
    url = "http://localhost:5000/api/residents"
    try:
        files = {'image': open(img_name, 'rb')}
        data = {'name': 'Barack Obama', 'mobile': '5551234567'}
        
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
    test_add_real_face()
