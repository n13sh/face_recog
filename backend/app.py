"""
Main Flask application for Smart Apartment Access Control System
"""
from flask import Flask, Response, jsonify, request, render_template, send_from_directory, redirect, url_for
from flask_cors import CORS
import os
from datetime import datetime

from config import SQLALCHEMY_DATABASE_URI, SQLALCHEMY_TRACK_MODIFICATIONS, BASE_DIR
from models import db, Resident, AccessLog, Alert
from detection_service import detection_service
from alert_service import alert_service
# import face_recognition
# import face_recognition
try:
    import face_recognition
    FACE_RECOGNITION_Available = True
except BaseException:
    FACE_RECOGNITION_Available = False
    face_recognition = None

    FACE_RECOGNITION_Available = False
    face_recognition = None

import cv2
from flask_login import LoginManager, login_user, logout_user, login_required, current_user

app = Flask(__name__, 
            static_folder='../frontend',
            template_folder='../frontend')
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = SQLALCHEMY_TRACK_MODIFICATIONS
app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production' # Required for sessions
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize database
# Initialize database
db.init_app(app)

# Initialize Login Manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

from models import User

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route('/')
def index():
    """Serve main monitoring page"""
    return render_template('index.html')


def log_debug(msg):
    with open("debug.log", "a") as f:
        f.write(f"{datetime.now()}: {msg}\n")

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page"""
    if current_user.is_authenticated:
        return redirect(url_for('admin'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        log_debug(f"Login attempt: User='{username}', Pass='{password}'")
        
        user = User.query.filter_by(username=username).first()
        
        if user:
             log_debug(f"User found: {user.username}")
             if user.check_password(password):
                 log_debug("Password check passed")
                 login_user(user)
                 return redirect(url_for('admin'))
             else:
                 log_debug("Password check FAILED")
        else:
             log_debug("User NOT found")
        
        return render_template('login.html', error='Invalid username or password')
    
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


@app.route('/admin')
@login_required
def admin():
    """Serve admin dashboard"""
    return render_template('admin.html')


@app.route('/video_feed')
def video_feed():
    """Tactical telemetry stream"""
    return Response(
        detection_service.generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/api/status')
def get_status():
    """Get current tactical status"""
    return jsonify(detection_service.get_current_status())


@app.route('/api/residents', methods=['GET'])
def get_residents():
    """Get all registered residents"""
    residents = Resident.query.filter_by(is_active=True).all()
    return jsonify([r.to_dict() for r in residents])


@app.route('/api/residents', methods=['POST'])
@login_required
def add_resident():
    """Add a new resident"""
    try:
        # Get form data
        name = request.form.get('name')
        mobile = request.form.get('mobile', '')
        
        if not name:
            return jsonify({'error': 'Name is required'}), 400
        
        # Check if resident already exists
        existing = Resident.query.filter_by(name=name).first()
        if existing:
            return jsonify({'error': 'Resident with this name already exists'}), 400
        
        # Get uploaded image
        if 'image' not in request.files:
            return jsonify({'error': 'No image uploaded'}), 400
        
        image_file = request.files['image']
        if image_file.filename == '':
            return jsonify({'error': 'No image selected'}), 400
        
        # Save image
        from config import RESIDENTS_DIR
        image_filename = f"{name.replace(' ', '_').lower()}.jpg"
        image_path = os.path.join(RESIDENTS_DIR, image_filename)
        image_file.save(image_path)
        
        log_debug(f"Processing new resident image: {image_path}")

        if not FACE_RECOGNITION_Available:
            # Check if face_service can handle it (via mock)
            if not face_service.generate_face_encoding:
                 os.remove(image_path)
                 log_debug("Face recognition unavailable")
                 return jsonify({'error': 'Face recognition is currently unavailable on server'}), 503

        # Generate face encoding
        # Use centralized service which handles real/mock logic
        face_encodings = face_service.generate_face_encoding(image_path)
        
        if not face_encodings or len(face_encodings) == 0:
            os.remove(image_path)  # Clean up
            log_debug("No face detected in uploaded image")
            return jsonify({'error': 'No face detected. Please ensure the photo has a clear, front-facing face with good lighting.'}), 400
        
        if len(face_encodings) > 1:
            os.remove(image_path)  # Clean up
            log_debug("Multiple faces detected")
            return jsonify({'error': 'Multiple faces detected. Please upload an image with only one person.'}), 400
        
        # Create resident record
        resident = Resident(
            name=name,
            mobile=mobile,
            image_path=image_path
        )
        resident.set_face_encoding(face_encodings[0])
        
        db.session.add(resident)
        db.session.commit()
        
        # No longer reloading face encodings
        
        return jsonify({
            'message': 'Resident added successfully',
            'resident': resident.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/residents/<int:resident_id>', methods=['DELETE'])
@login_required
def delete_resident(resident_id):
    """Delete (permanently remove) a resident"""
    resident = Resident.query.get(resident_id)
    if not resident:
        return jsonify({'error': 'Resident not found'}), 404
    
    # 1. Remove associated image file
    try:
        if resident.image_path and os.path.exists(resident.image_path):
            os.remove(resident.image_path)
            print(f"Deleted image: {resident.image_path}")
    except Exception as e:
        print(f"Error deleting image file: {e}")

    # 2. Access logs are CASCADE deleted if configured, otherwise we manual delete
    # Let's manually delete to be safe
    AccessLog.query.filter_by(resident_id=resident.id).delete()
    
    # 3. Delete resident record
    db.session.delete(resident)
    db.session.commit()
    
    # No longer reloading face encodings
    
    return jsonify({'message': 'Resident permanently removed'})


@app.route('/api/access-logs', methods=['GET'])
def get_access_logs():
    """Get access logs with optional filtering"""
    limit = request.args.get('limit', 50, type=int)
    status = request.args.get('status')  # 'granted' or 'denied'
    
    query = AccessLog.query
    if status:
        query = query.filter_by(status=status)
    
    logs = query.order_by(AccessLog.timestamp.desc()).limit(limit).all()
    return jsonify([log.to_dict() for log in logs])


@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get security alerts"""
    limit = request.args.get('limit', 20, type=int)
    alerts = alert_service.get_recent_alerts(limit)
    return jsonify(alerts)


@app.route('/api/alerts/<int:alert_id>/resolve', methods=['POST'])
@login_required
def resolve_alert(alert_id):
    """Mark an alert as resolved"""
    if alert_service.mark_alert_resolved(alert_id):
        return jsonify({'message': 'Alert resolved'})
    return jsonify({'error': 'Alert not found'}), 404


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    total_residents = Resident.query.filter_by(is_active=True).count()
    total_access_logs = AccessLog.query.count()
    granted_today = AccessLog.query.filter(
        AccessLog.status == 'granted',
        AccessLog.timestamp >= datetime.utcnow().replace(hour=0, minute=0, second=0)
    ).count()
    denied_today = AccessLog.query.filter(
        AccessLog.status == 'denied',
        AccessLog.timestamp >= datetime.utcnow().replace(hour=0, minute=0, second=0)
    ).count()
    unresolved_alerts = Alert.query.filter_by(is_resolved=False).count()
    
    return jsonify({
        'total_residents': total_residents,
        'total_access_logs': total_access_logs,
        'granted_today': granted_today,
        'denied_today': denied_today,
        'unresolved_alerts': unresolved_alerts
    })


@app.route('/snapshots/<path:filename>')
def serve_snapshot(filename):
    """Serve snapshot images"""
    from config import SNAPSHOTS_DIR
    return send_from_directory(SNAPSHOTS_DIR, filename)


@app.route('/residents/<path:filename>')
def serve_resident_image(filename):
    """Serve resident images"""
    from config import RESIDENTS_DIR
    return send_from_directory(RESIDENTS_DIR, filename)


def init_app():
    """Initialize application"""
    with app.app_context():
        # Create database tables
        db.create_all()
        
        # Load known faces
        face_service.load_known_faces()
        
        # Initialize camera/face service
        try:
            if not detection_service.camera:
                detection_service.initialize_camera(app)
            print("✓ Camera initialized")
        except Exception as e:
            print(f"Error initializing camera: {e}")
            print("  Please ensure webcam is connected")
        
        print("✓ Application initialized")


if __name__ == '__main__':
    init_app()
    print("\n" + "="*50)
    print("Smart Apartment Access Control System")
    print("="*50)
    print(f"Main Interface: http://localhost:5000")
    print(f"Admin Dashboard: http://localhost:5000/admin")
    print("="*50 + "\n")
    
    # FLASK_DEBUG=1 can cause the reloader to spawn a child process, initializing camera twice.
    # To avoid "camera not working" or "resource busy" errors, we disable the reloader or use use_reloader=False if running directly.
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False, threaded=True)
