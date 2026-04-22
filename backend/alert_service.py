"""
Alert notification service for security events
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from datetime import datetime, timedelta
import os
from config import (
    ENABLE_EMAIL_ALERTS, EMAIL_SENDER, EMAIL_PASSWORD, 
    EMAIL_RECIPIENT, SMTP_SERVER, SMTP_PORT,
    STRANGER_ALERT_COOLDOWN
)
from models import db, Alert


class AlertService:
    """Handles security alerts and notifications"""
    
    def __init__(self):
        self.last_stranger_alert = None
    
    def should_send_stranger_alert(self):
        """Check if enough time has passed since last stranger alert"""
        if self.last_stranger_alert is None:
            return True
        
        time_since_last = datetime.utcnow() - self.last_stranger_alert
        return time_since_last.total_seconds() >= STRANGER_ALERT_COOLDOWN
    
    def create_alert(self, alert_type, description, snapshot_path=None):
        """Create and log an alert in the database"""
        alert = Alert(
            alert_type=alert_type,
            description=description,
            snapshot_path=snapshot_path
        )
        db.session.add(alert)
        db.session.commit()
        return alert
    
    def send_stranger_alert(self, snapshot_path=None):
        """Send alert when stranger is detected"""
        if not self.should_send_stranger_alert():
            return False
        
        # Create database alert
        alert = self.create_alert(
            alert_type='stranger_detected',
            description='Unknown person detected at entrance',
            snapshot_path=snapshot_path
        )
        
        # Send email notification if enabled
        if ENABLE_EMAIL_ALERTS:
            self._send_email_alert(
                subject='🚨 Security Alert: Stranger Detected',
                body=f'An unknown person was detected at your apartment entrance at {alert.timestamp.strftime("%Y-%m-%d %H:%M:%S")}.',
                snapshot_path=snapshot_path
            )
        
        self.last_stranger_alert = datetime.utcnow()
        return True
    
    def send_behavior_alert(self, description, snapshot_path=None):
        """Send alert for suspicious behavior (future enhancement)"""
        alert = self.create_alert(
            alert_type='suspicious_behavior',
            description=description,
            snapshot_path=snapshot_path
        )
        
        if ENABLE_EMAIL_ALERTS:
            self._send_email_alert(
                subject='⚠️ Security Alert: Suspicious Behavior',
                body=f'Suspicious behavior detected: {description}\nTime: {alert.timestamp.strftime("%Y-%m-%d %H:%M:%S")}',
                snapshot_path=snapshot_path
            )
        
        return True
    
    def _send_email_alert(self, subject, body, snapshot_path=None):
        """Send email notification with optional image attachment"""
        try:
            msg = MIMEMultipart()
            msg['From'] = EMAIL_SENDER
            msg['To'] = EMAIL_RECIPIENT
            msg['Subject'] = subject
            
            # Add body
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach snapshot if available
            if snapshot_path and os.path.exists(snapshot_path):
                with open(snapshot_path, 'rb') as f:
                    img = MIMEImage(f.read())
                    img.add_header('Content-Disposition', 'attachment', filename='snapshot.jpg')
                    msg.attach(img)
            
            # Send email
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"Failed to send email alert: {e}")
            return False
    
    def get_recent_alerts(self, limit=10):
        """Get recent alerts from database"""
        alerts = Alert.query.order_by(Alert.timestamp.desc()).limit(limit).all()
        return [alert.to_dict() for alert in alerts]
    
    def mark_alert_resolved(self, alert_id):
        """Mark an alert as resolved"""
        alert = Alert.query.get(alert_id)
        if alert:
            alert.is_resolved = True
            db.session.commit()
            return True
        return False


# Global alert service instance
alert_service = AlertService()
