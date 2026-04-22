"""
Tactical Detection Service for Military Helmet HUD
Uses YOLOv8 for real-time object detection and situational awareness.
"""
import cv2
import numpy as np
from datetime import datetime
import os
import threading
from ultralytics import YOLO
from backend.config import (
    YOLO_MODEL_PATH, DETECTION_THRESHOLD, TACTICAL_CLASSES,
    SNAPSHOTS_DIR, CAMERA_INDEX
)
from backend.models import db, AccessLog, Alert
from backend.alert_service import alert_service

class MilitaryDetectionService:
    """Handles tactical object detection, HUD rendering, and situational awareness"""
    
    def __init__(self):
        # Load YOLO Model
        print(f"Loading Tactical HUD Model from {YOLO_MODEL_PATH}...")
        try:
            self.model = YOLO(YOLO_MODEL_PATH)
            print("✅ Tactical HUD Model loaded successfully")
        except Exception as e:
            print(f"⚠️ Warning: Could not load model from path. Loading default yolov8n.pt. Error: {e}")
            self.model = YOLO('yolov8n.pt')
        
        self.camera = None
        self.current_status = {
            'type': 'scanning',  # 'scanning', 'threat_detected', 'cleared'
            'message': 'HUD INITIALIZED. SCANNING...',
            'detections': [],
            'threat_level': 'LOW',
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Threading and State
        self.frame_to_process = None
        self.latest_results = None
        self.processing_thread = None
        self.is_running = False
        self.lock = threading.Lock()
        self.app = None
        
        # Logging Cooldown
        self.last_log_time = {} # {class_name: timestamp}
        self.LOG_COOLDOWN = 5 # seconds
        
    def initialize_camera(self, app_instance=None):
        """Initialize telemetry feed and processing engine"""
        if app_instance:
            self.app = app_instance
            
        if self.camera is not None and self.camera.isOpened():
            return

        if os.name == 'nt':
             self.camera = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
        else:
             self.camera = cv2.VideoCapture(CAMERA_INDEX)

        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        if not self.camera.isOpened():
            raise Exception(f"CRITICAL: OPTICAL SENSOR AT INDEX {CAMERA_INDEX} OFFLINE")
        
        print("Optical sensors online")

        if not self.is_running:
            self.is_running = True
            self.processing_thread = threading.Thread(target=self._processing_loop, daemon=True)
            self.processing_thread.start()
            print("HUD Processing engine engaged")
    
    def release_camera(self):
        """Disengage optical sensors"""
        self.is_running = False
        if self.camera:
            self.camera.release()
            self.camera = None

    def _processing_loop(self):
        """Background engine for tactical analysis"""
        while self.is_running:
            if self.frame_to_process is None:
                import time
                time.sleep(0.01)
                continue
                
            with self.lock:
                frame = self.frame_to_process.copy()
                self.frame_to_process = None
            
            try:
                # YOLO Prediction
                results = self.model.predict(frame, conf=DETECTION_THRESHOLD, verbose=False)
                
                with self.lock:
                    self.latest_results = results[0]
                
                # Update Situational Awareness
                self._update_tactical_status(results[0], frame)

            except Exception as e:
                print(f"HUD Engine Error: {e}")

    def _update_tactical_status(self, result, frame):
        """Analyze detections and update HUD telemetry"""
        current_time = datetime.utcnow().timestamp()
        detections = []
        threat_detected = False
        
        for box in result.boxes:
            cls_id = int(box.cls[0])
            label = self.model.names[cls_id]
            conf = float(box.conf[0])
            
            # Only track tactical classes
            if label in TACTICAL_CLASSES or label == 'person':
                detections.append({'label': label.upper(), 'conf': conf})
                
                # Specific Threat Logic (simplified)
                if label in ['knife', 'gun', 'scissors']: # Scissors as proxy if gun/knife not in coco
                    threat_detected = True
                
                # Log to Intelligence Database if cooldown passed
                last_time = self.last_log_time.get(label, 0)
                if current_time - last_time > self.LOG_COOLDOWN:
                    self.last_log_time[label] = current_time
                    if self.app:
                        with self.app.app_context():
                            self._log_tactical_event(label, conf, frame)

        # Update status
        self.current_status = {
            'type': 'threat_detected' if threat_detected else 'scanning',
            'message': '⚠️ THREAT DETECTED' if threat_detected else 'STATUS: NOMINAL. SCANNING...',
            'detections': detections,
            'threat_level': 'HIGH' if threat_detected else 'LOW',
            'timestamp': datetime.utcnow().isoformat()
        }

    def _log_tactical_event(self, label, conf, frame):
        """Add intelligence to tactical logs"""
        try:
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            filename = f"intel_{label}_{timestamp}.jpg"
            filepath = os.path.join(SNAPSHOTS_DIR, filename)
            cv2.imwrite(filepath, frame)
            
            log = AccessLog(
                resident_name=label.upper(),
                status='IDENTIFIED',
                snapshot_path=filename
            )
            db.session.add(log)
            db.session.commit()
        except Exception as e:
            print(f"Intel Log Error: {e}")

    def generate_frames(self):
        """Tactical HUD stream generator"""
        import time
        while True:
            if self.camera is None or not self.camera.isOpened():
                time.sleep(1)
                continue
            
            success, frame = self.camera.read()
            if not success:
                continue
            
            with self.lock:
                if self.frame_to_process is None:
                    self.frame_to_process = frame.copy()
                results = self.latest_results
            
            # Draw HUD Overlay
            hud_frame = self._draw_hud(frame, results)
            
            ret, buffer = cv2.imencode('.jpg', hud_frame)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            time.sleep(0.033)

    def _draw_hud(self, frame, results):
        """Render Tactical HUD Overlay"""
        overlay = frame.copy()
        h, w, _ = frame.shape
        
        # Draw HUD Frame Corners
        color = (0, 255, 0) # Green for default HUD
        if self.current_status['threat_level'] == 'HIGH':
            color = (0, 0, 255) # Red for threat
            
        thick = 2
        length = 40
        # TR
        cv2.line(overlay, (w-length, 20), (w-20, 20), color, thick)
        cv2.line(overlay, (w-20, 20), (w-20, length), color, thick)
        # TL
        cv2.line(overlay, (20, 20), (length, 20), color, thick)
        cv2.line(overlay, (20, 20), (20, length), color, thick)
        # BR
        cv2.line(overlay, (w-length, h-20), (w-20, h-20), color, thick)
        cv2.line(overlay, (w-20, h-20), (w-20, h-length), color, thick)
        # BL
        cv2.line(overlay, (20, h-20), (length, h-20), color, thick)
        cv2.line(overlay, (20, h-20), (20, h-length), color, thick)

        # Crosshair
        cv2.drawMarker(overlay, (w//2, h//2), color, cv2.MARKER_CROSS, 20, 1)

        # Draw Telemetry Text
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(overlay, f"SENSORS: ONLINE", (30, 40), font, 0.5, color, 1)
        cv2.putText(overlay, f"THREAT LEVEL: {self.current_status['threat_level']}", (30, 60), font, 0.5, color, 1)
        cv2.putText(overlay, f"LAT: 34.0522 N", (30, 80), font, 0.5, color, 1)
        cv2.putText(overlay, f"LON: 118.2437 W", (30, 100), font, 0.5, color, 1)
        
        # Scanlines effect
        for y in range(0, h, 4):
            cv2.line(overlay, (0, y), (w, y), (0, 0, 0), 1)

        if results:
            for box in results.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cls_id = int(box.cls[0])
                label = self.model.names[cls_id]
                conf = float(box.conf[0])
                
                if label in TACTICAL_CLASSES or label == 'person':
                    box_color = (0, 0, 255) if label in ['gun', 'knife'] else (0, 255, 0)
                    cv2.rectangle(overlay, (x1, y1), (x2, y2), box_color, 2)
                    
                    # Target info tag
                    tag_y = y1 - 10 if y1 > 20 else y1 + 20
                    cv2.putText(overlay, f"TGT: {label.upper()} [{conf*100:.1f}%]", (x1, tag_y), font, 0.5, box_color, 1)

        # Transparency blend
        alpha = 0.8
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
        
        return frame

    def get_current_status(self):
        return self.current_status

detection_service = MilitaryDetectionService()
