
import requests
import sys

BASE_URL = "http://localhost:5000"

def test_endpoints():
    print("Testing endpoints...")
    
    # 1. Access Index (Public)
    try:
        resp = requests.get(f"{BASE_URL}/")
        print(f"GET /: {resp.status_code} " + ("OK" if resp.status_code == 200 else "FAIL"))
    except Exception as e:
        print(f"GET /: Failed - {e}")
        return

    # 2. Access Admin (Unauthorized) -> Should Redirect to Login
    try:
        resp = requests.get(f"{BASE_URL}/admin", allow_redirects=False)
        print(f"GET /admin (Unauth): {resp.status_code} " + ("OK" if resp.status_code == 302 else "FAIL"))
        if resp.status_code == 302:
            print(f"  Redirects to: {resp.headers.get('Location')}")
    except Exception as e:
        print(f"GET /admin: Failed - {e}")

    # 3. Login Flow
    print("\nTesting Login Flow...")
    session = requests.Session()
    login_data = {'username': 'admin', 'password': 'admin123'}
    
    try:
        # Initial login post
        resp = session.post(f"{BASE_URL}/login", data=login_data, allow_redirects=True)
        print(f"POST /login: {resp.status_code}")
        
        # Check if we are at admin page now
        if "/admin" in resp.url and resp.status_code == 200:
             print("  Login Successful: Redirected to /admin")
        else:
             print(f"  Login Failed. Current URL: {resp.url}")

        # 4. Access Admin (Authorized)
        resp = session.get(f"{BASE_URL}/admin")
        print(f"GET /admin (Auth): {resp.status_code} " + ("OK" if resp.status_code == 200 else "FAIL"))
        
        # 5. Logout
        resp = session.get(f"{BASE_URL}/logout", allow_redirects=False)
        print(f"GET /logout: {resp.status_code} " + ("OK" if resp.status_code == 302 else "FAIL"))

    except Exception as e:
        print(f"Login Flow Failed: {e}")

    # 6. Check Video Feed
    print("\nTesting Video Feed...")
    try:
        with requests.get(f"{BASE_URL}/video_feed", stream=True, timeout=5) as r:
            print(f"GET /video_feed: {r.status_code}")
            print(f"Content-Type: {r.headers.get('Content-Type')}")
            if r.status_code == 200 and 'multipart/x-mixed-replace' in r.headers.get('Content-Type', ''):
                print("Video stream active.")
                # Read a bit to confirm
                chunk = next(r.iter_content(chunk_size=1024))
                if chunk:
                    print("  Received video data chunk.")
            else:
                print("Video stream FAILED or invalid content type.")
    except Exception as e:
        print(f"Video Feed Error: {e}")

if __name__ == "__main__":
    test_endpoints()
