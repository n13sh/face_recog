
import sys
import os
sys.path.insert(0, os.path.abspath('.'))
sys.path.insert(0, os.path.abspath('backend'))

from backend.app import app, db
from backend.models import User

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if admin:
        print("Admin exists")
    else:
        print("Admin does not exist - creating")
        admin = User(username='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin created")
