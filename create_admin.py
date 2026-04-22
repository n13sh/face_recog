
import sys
import os
import logging

# Set up logging to file
logging.basicConfig(filename='admin_creation_log.txt', level=logging.DEBUG, 
                    format='%(asctime)s %(levelname)s: %(message)s')

def log(msg):
    print(msg)
    logging.info(msg)

try:
    # Add backend to path so we can import modules as if we were in backend/
    sys.path.insert(0, os.path.join(os.getcwd(), 'backend'))

    # Import directly from module names, matching app.py's structure
    from app import app, db
    from models import User

    with app.app_context():
        # Ensure database tables exist
        db.create_all()
        log("Database tables checked.")

        admin = User.query.filter_by(username='admin').first()
        if not admin:
            log("Admin user missing. Creating...")
            try:
                admin = User(username='admin')
                admin.set_password('admin123')
                db.session.add(admin)
                db.session.commit()
                log("Admin user created successfully.")
            except Exception as e:
                log(f"Failed to create admin: {e}")
                db.session.rollback()
        else:
            log("Admin user already exists. Updating password...")
            try:
                 admin.set_password('admin123')
                 db.session.commit()
                 log("Admin password updated.")
                 # Print the hash for debug
                 log(f"New hash: {admin.password_hash}")
            except Exception as e:
                 log(f"Failed to update password: {e}")

except Exception as e:
    log(f"Fatal Error: {e}")
    import traceback
    traceback.print_exc()
    with open('admin_creation_log.txt', 'a') as f:
        traceback.print_exc(file=f)
