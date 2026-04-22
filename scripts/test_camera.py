"""
Test camera connectivity and display live feed
"""
import cv2

def test_camera():
    print("Testing camera...")
    print("Press 'q' to quit\n")
    
    # Try to open camera
    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        print("✗ Error: Could not open camera")
        print("  Please check:")
        print("  - Camera is connected")
        print("  - Camera permissions are granted")
        print("  - No other application is using the camera")
        return False
    
    print("✓ Camera opened successfully")
    print("  Displaying live feed...")
    print("  Press 'q' to quit")
    
    while True:
        ret, frame = camera.read()
        
        if not ret:
            print("✗ Error: Failed to read frame")
            break
        
        # Display frame
        cv2.imshow('Camera Test - Press Q to quit', frame)
        
        # Check for 'q' key
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    camera.release()
    cv2.destroyAllWindows()
    
    print("\n✓ Camera test complete")
    return True


if __name__ == '__main__':
    print("="*60)
    print("Camera Connectivity Test")
    print("="*60 + "\n")
    
    test_camera()
