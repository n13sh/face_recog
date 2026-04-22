"""
Configuration settings for the Smart Apartment Access Control System
"""
import os

# Base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Database settings
DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'database.db')
SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Resident images directory
RESIDENTS_DIR = os.path.join(BASE_DIR, 'data', 'residents')
SNAPSHOTS_DIR = os.path.join(BASE_DIR, 'data', 'snapshots')

# YOLO Object Detection settings
YOLO_MODEL_PATH = os.path.join(BASE_DIR, 'models', 'yolov8n.pt')
DETECTION_THRESHOLD = 0.45
TACTICAL_CLASSES = ['person', 'bicycle', 'car', 'motorcycle', 'bus', 'truck', 'traffic light', 'fire hydrant', 'stop sign', 'backpack', 'umbrella', 'handbag', 'suitcase', 'knife', 'baseball bat', 'cell phone', 'bottle', 'scissors']

# Alert settings
STRANGER_THREAT_THRESHOLD = 0.7 # Confidence for threat detection
DETECTION_COOLDOWN = 5 # Seconds between logging same detected object

# Alert settings
ENABLE_EMAIL_ALERTS = False  # Set to True to enable email notifications
EMAIL_SENDER = 'your-email@gmail.com'
EMAIL_PASSWORD = 'your-app-password'
EMAIL_RECIPIENT = 'owner-email@gmail.com'
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587

# Door lock simulation (set to True for GPIO integration)
ENABLE_HARDWARE_LOCK = False
GPIO_LOCK_PIN = 17  # BCM pin number for relay module

# UI settings
STATUS_UPDATE_INTERVAL = 500  # Milliseconds between frontend status polls

# Logging
LOG_ACCESS_EVENTS = True
LOG_ALERTS = True
KEEP_SNAPSHOTS_DAYS = 7  # Days to keep snapshot images

# Create necessary directories
os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
os.makedirs(RESIDENTS_DIR, exist_ok=True)
os.makedirs(SNAPSHOTS_DIR, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'models'), exist_ok=True)
