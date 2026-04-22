"""
Face recognition service for real-time video processing and access control
"""
import cv2
import numpy as np
from datetime import datetime
import os
import threading
from flask import current_app as app
from config import (
    FACE_RECOGNITION_TOLERANCE, FACE_DETECTION_MODEL,
    FRAME_RESIZE_FACTOR, CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT,
    SNAPSHOTS_DIR, ENABLE_HARDWARE_LOCK, GPIO_LOCK_PIN
)
from models import db, Resident, AccessLog
from alert_service import alert_service

# Try to import face_recognition, handle failure gracefully
try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
    print("✅ face_recognition library loaded successfully")
except Exception as e:
    print(f"⚠️ Warning: face_recognition library failed to load ({e}). Using Mock Implementation.")
    try:
        import mock_face_recognition as face_recognition
        FACE_RECOGNITION_AVAILABLE = True # Technically available via mock, so logic runs
    except ImportError:
        print("❌ Critical: Could not load mock_face_recognition either.")
        FACE_RECOGNITION_AVAILABLE = False
        face_recognition = None



class FaceRecognitionService:
    """Handles face detection, recognition, and access control logic"""
    
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_ids = []
        self.camera = None
        self.current_status = {
            'type': 'idle',  # 'idle', 'granted', 'denied', 'alert'
            'message': 'System Ready',
            'resident_name': None,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Threading and State
        self.frame_to_process = None
        self.latest_annotations = {'locations': [], 'names': []}
        self.processing_thread = None
        self.is_running = False
        self.lock = threading.Lock()
        self.app = None  # Store Flask app for context in thread
        
        # Cooldown management
        self.last_access_time = {}  # {name: timestamp}
        self.last_stranger_log_time = 0
        self.ACCESS_COOLDOWN = 10  # Seconds before logging/granting access again for same person
        self.STRANGER_LOG_COOLDOWN = 10 

        self.gpio = None
        
        # Initialize GPIO
        if ENABLE_HARDWARE_LOCK:
            try:
                import RPi.GPIO as GPIO
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(GPIO_LOCK_PIN, GPIO.OUT)
                GPIO.output(GPIO_LOCK_PIN, GPIO.LOW)
                self.gpio = GPIO
            except ImportError:
                print("RPi.GPIO not available. Hardware lock disabled.")
                self.gpio = None
        else:
            self.gpio = None

    def load_known_faces(self):
        """Load all registered residents from database and generate encodings"""
        try:
            residents = Resident.query.filter_by(is_active=True).all()
        except Exception:
            # Fallback if DB context is missing (shouldn't happen in app context)
            print("Warning: Could not query residents. Is app context active?")
            return

        # Use local temporary lists to build data
        temp_encodings = []
        temp_names = []
        temp_ids = []
        
        if not FACE_RECOGNITION_AVAILABLE:
            print("Skipping known faces load - Face recognition unavailable")
            return

        for resident in residents:
            try:
                encoding = np.array(resident.get_face_encoding())
                temp_encodings.append(encoding)
                temp_names.append(resident.name)
                temp_ids.append(resident.id)
            except Exception as e:
                print(f"Error loading encoding for {resident.name}: {e}")
        
        # Update shared state safely
        with self.lock:
            self.known_face_encodings = temp_encodings
            self.known_face_names = temp_names
            self.known_face_ids = temp_ids
        
        print(f"Loaded {len(self.known_face_encodings)} resident face encodings")
    
    def initialize_camera(self, app_instance=None):
        """Initialize webcam capture and processing thread"""
        if app_instance:
            self.app = app_instance
            
        if self.camera is not None and self.camera.isOpened():
            return

        current_camera_index = CAMERA_INDEX
        # On Windows, sometimes backend needs to be enforced or index + cv2.CAP_DSHOW
        # On Windows, using CAP_DSHOW is often more stable for webcams
        if os.name == 'nt':
             self.camera = cv2.VideoCapture(current_camera_index, cv2.CAP_DSHOW)
        else:
             self.camera = cv2.VideoCapture(current_camera_index)

        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        if not self.camera.isOpened():
            raise Exception(f"Could not open camera at index {current_camera_index}")
        
        print("Camera initialized successfully")

        # Start background processing
        if not self.is_running:
            self.is_running = True
            self.processing_thread = threading.Thread(target=self._processing_loop, daemon=True)
            self.processing_thread.start()
            print("Face processing thread started")
        else:
             print("Processing thread already running")
    
    def release_camera(self):
        """Release camera resources"""
        self.is_running = False
        if self.camera:
            self.camera.release()
            self.camera = None
    
    def unlock_door(self):
        """Simulate or trigger door unlock"""
        if self.gpio:
            self.gpio.output(GPIO_LOCK_PIN, GPIO.HIGH)
            import time
            time.sleep(3)
            self.gpio.output(GPIO_LOCK_PIN, GPIO.LOW)
        else:
            print("🔓 DOOR UNLOCKED (Simulation)")
    
    def save_snapshot(self, frame, prefix='snapshot'):
        """Save a snapshot of the current frame"""
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        filename = f"{prefix}_{timestamp}.jpg"
        filepath = os.path.join(SNAPSHOTS_DIR, filename)
        cv2.imwrite(filepath, frame)
        return filepath
    
    def _processing_loop(self):
        """Background thread loop for face recognition"""
        # Limit processing FPS to save resources (e.g. 2 FPS for recognition is enough)
        PROCESSING_INTERVAL = 0.5  # 2 FPS - Significantly reduces CPU load
        
        while self.is_running:
            loop_start = datetime.utcnow().timestamp()
            
            if self.frame_to_process is None:
                import time
                time.sleep(0.01) # Short sleep to prevent spinning
                continue
                
            # Get latest frame locally
            with self.lock:
                frame_bgr = self.frame_to_process.copy()
                self.frame_to_process = None # Clear it so we don't re-process duplicate
            
            if frame_bgr is None: 
                continue

            if not FACE_RECOGNITION_AVAILABLE:
                # Still need to handle access logic or just sleep?
                # If unavailable, we just skip processing
                continue

            try:
                # Resize for speed (0.25 is much faster)
                resize_factor = 0.25
                rgb_small_frame = cv2.resize(frame_bgr, (0, 0), fx=resize_factor, fy=resize_factor)
                rgb_small_frame = cv2.cvtColor(rgb_small_frame, cv2.COLOR_BGR2RGB)
                
                face_locations = face_recognition.face_locations(rgb_small_frame, model=FACE_DETECTION_MODEL)
                face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                
                face_names = []
                face_ids = []
                
                for face_encoding in face_encodings:
                    matches = face_recognition.compare_faces(
                        self.known_face_encodings, 
                        face_encoding, 
                        tolerance=FACE_RECOGNITION_TOLERANCE
                    )
                    name = "Unknown"
                    resident_id = None
                    
                    if len(self.known_face_encodings) > 0:
                        face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                        best_match_index = np.argmin(face_distances)
                        if matches[best_match_index]:
                            name = self.known_face_names[best_match_index]
                            resident_id = self.known_face_ids[best_match_index]
                    
                    face_names.append(name)
                    face_ids.append(resident_id)
                
                # Update shared state
                with self.lock:
                    self.latest_annotations = {
                        'locations': face_locations,
                        'names': face_names
                    }
                
                # Handle Logic (Grant/Deny/Alert) - PASS original frame copy for snapshot
                self._handle_access_logic(face_names, face_ids, frame_bgr)

            except Exception as e:
                print(f"Error in processing loop: {e}")
            
            # FPS Limiter
            elapsed = datetime.utcnow().timestamp() - loop_start
            if elapsed < PROCESSING_INTERVAL:
                import time
                time.sleep(PROCESSING_INTERVAL - elapsed)

    def _handle_access_logic(self, face_names, face_ids, frame):
        """Process access rules based on recognized faces"""
        current_time = datetime.utcnow().timestamp()
        
        # If no faces, reset to idle after a timeout? 
        if not face_names:
            pass 

        for i, name in enumerate(face_names):
            if name != "Unknown":
                # Check cooldown
                last_time = self.last_access_time.get(name, 0)
                if current_time - last_time > self.ACCESS_COOLDOWN:
                    # Grant Access
                    print(f"Access Granted to {name}")
                    self.last_access_time[name] = current_time
                    
                    # Update status
                    self.current_status = {
                        'type': 'granted',
                        'message': f'Welcome, {name}. Access Granted.',
                        'resident_name': name,
                        'timestamp': datetime.utcnow().isoformat()
                    }
                    
                    # Async task: Log and Unlock
                    if self.app:
                        with self.app.app_context():
                            self._perform_db_actions(name, face_ids[i], 'granted', frame)
                    else:
                        print("Error: No app context for DB actions")
                    
                    self.unlock_door()
            else:
                # Stranger Logic
                if current_time - self.last_stranger_log_time > self.STRANGER_LOG_COOLDOWN:
                    print("Stranger Detected")
                    self.last_stranger_log_time = current_time
                    self.current_status = {
                        'type': 'denied',
                        'message': 'Unknown Visitor. Access Denied.',
                        'resident_name': None,
                        'timestamp': datetime.utcnow().isoformat()
                    }
                    if self.app:
                        with self.app.app_context():
                             self._perform_db_actions('Unknown', None, 'denied', frame)

    def _perform_db_actions(self, name, resident_id, status, frame):
        """Helper to safely interact with DB"""
        try:
            snapshot_path = self.save_snapshot(frame, prefix=f'access_{name}')
            access_log = AccessLog(
                resident_name=name,
                resident_id=resident_id,
                status=status,
                snapshot_path=snapshot_path
            )
            db.session.add(access_log)
            db.session.commit()
            
            if status == 'denied':
                if alert_service.send_stranger_alert(snapshot_path):
                     self.current_status['type'] = 'alert'
                     self.current_status['message'] = '⚠️ Warning: Suspicious Activity Detected!'
        except Exception as e:
            print(f"DB Action Error: {e}")
            db.session.rollback()

    def generate_face_encoding(self, image_path):
        """Helper to generate encoding for a single image (used by registration)"""
        if not FACE_RECOGNITION_AVAILABLE:
             # If we don't have real OR mock, we can't do anything
             return None
        
        try:
            image = face_recognition.load_image_file(image_path)
            encodings = face_recognition.face_encodings(image)
            return encodings
        except Exception as e:
            print(f"Error generating encoding: {e}")
            return []

    def generate_frames(self):
        """Generator function for video streaming with error handling"""
        import time
        
        while True:
            # Reconnection logic
            if self.camera is None or not self.camera.isOpened():
                print("Camera not active. Attempting to reconnect...")
                try:
                    self.initialize_camera()
                    time.sleep(1) # Wait for camera to warm up
                except:
                    time.sleep(2) # Wait before retry
                    continue
            
            try:
                success, frame = self.camera.read()
                if not success:
                    with open("debug.log", "a") as f:
                        f.write(f"{datetime.utcnow()}: Failed to read frame (success=False). Reconnecting...\n")
                    self.release_camera()
                    continue
                
                # with open("debug.log", "a") as f: f.write("Frame read\n")
                
                # Send to processing thread (Non-blocking)
                # We only overwrite if previous frame is taken, to avoid lag
                with self.lock:
                    if self.frame_to_process is None:
                        self.frame_to_process = frame.copy()
                    
                    # Get latest annotations
                    locations = self.latest_annotations.get('locations', [])
                    names = self.latest_annotations.get('names', [])
                
                # Draw annotations on the DISPLAY frame
                annotated_frame = self._draw_annotations(frame, locations, names)
                
                # Encode frame as JPEG
                ret, buffer = cv2.imencode('.jpg', annotated_frame)
                frame_bytes = buffer.tobytes()
                
                # Yield frame
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                
                # IMPORTANT: Control FPS of the STREAM to prevent browser lag
                # 30 FPS = ~0.033s
                time.sleep(0.03)
                
            except Exception as e:
                print(f"Stream error: {e}")
                time.sleep(1)

    def _draw_annotations(self, frame, face_locations, face_names):
        """Draw bounding boxes and labels on frame"""
        # Scale = 4.0 since we used 0.25 for resizing
        scale = 4 
 
        
        for (top, right, bottom, left), name in zip(face_locations, face_names):
            top *= scale
            right *= scale
            bottom *= scale
            left *= scale
            
            if name == "Unknown":
                color = (0, 0, 255)
                label_bg = (0, 0, 200)
            else:
                color = (0, 255, 0)
                label_bg = (0, 200, 0)
            
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), label_bg, cv2.FILLED)
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(frame, name, (left + 6, bottom - 6), font, 0.6, (255, 255, 255), 1)
        
        return frame
    
    def get_current_status(self):
        """Return the current recognition status"""
        return self.current_status


face_service = FaceRecognitionService()
