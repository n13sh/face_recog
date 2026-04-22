
import time
import socket
import sys

def wait_for_port(port, host='localhost', timeout=30.0):
    start_time = time.time()
    while True:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except (OSError, ConnectionRefusedError):
            if time.time() - start_time >= timeout:
                return False
            time.sleep(0.1)

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    if wait_for_port(port):
        print(f"Port {port} is ready.")
        sys.exit(0)
    else:
        print(f"Port {port} timed out.")
        sys.exit(1)
