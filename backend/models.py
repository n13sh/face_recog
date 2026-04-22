"""
Database models for the Smart Apartment Access Control System
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class Resident(db.Model):
    """Model for registered residents"""
    __tablename__ = 'residents'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    mobile = db.Column(db.String(15), nullable=True)
    image_path = db.Column(db.String(255), nullable=False)
    face_encoding = db.Column(db.Text, nullable=False)  # JSON serialized encoding
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    access_logs = db.relationship('AccessLog', backref='resident_ref', lazy=True)
    
    def __repr__(self):
        return f'<Resident {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'mobile': self.mobile,
            'image_path': self.image_path,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active
        }
    
    def get_face_encoding(self):
        """Deserialize face encoding from JSON"""
        return json.loads(self.face_encoding)
    
    def set_face_encoding(self, encoding):
        """Serialize face encoding to JSON"""
        self.face_encoding = json.dumps(encoding.tolist())


class AccessLog(db.Model):
    """Model for access attempt logs"""
    __tablename__ = 'access_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    resident_name = db.Column(db.String(100), nullable=True)
    resident_id = db.Column(db.Integer, db.ForeignKey('residents.id'), nullable=True)
    status = db.Column(db.String(20), nullable=False)  # 'granted', 'denied'
    snapshot_path = db.Column(db.String(255), nullable=True)
    
    def __repr__(self):
        return f'<AccessLog {self.resident_name} - {self.status} at {self.timestamp}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'resident_name': self.resident_name or 'Unknown',
            'status': self.status,
            'snapshot_path': self.snapshot_path
        }


class Alert(db.Model):
    """Model for security alerts"""
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    alert_type = db.Column(db.String(50), nullable=False)  # 'stranger_detected', 'suspicious_behavior'
    description = db.Column(db.Text, nullable=False)
    snapshot_path = db.Column(db.String(255), nullable=True)
    is_resolved = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<Alert {self.alert_type} at {self.timestamp}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'alert_type': self.alert_type,
            'description': self.description,
            'snapshot_path': self.snapshot_path,
            'is_resolved': self.is_resolved
        }


class User(db.Model):
    """Model for admin users"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        from werkzeug.security import generate_password_hash
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)

    # Flask-Login integration
    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)
