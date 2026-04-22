# 📖 Setup Guide

Complete step-by-step guide to set up the Smart Apartment Access Control System.

## Prerequisites

- Windows 10/11, macOS, or Linux
- Python 3.8 or higher
- Webcam (built-in or USB)
- Internet connection (for initial setup)

## Step 1: Verify Python Installation

Open Command Prompt (Windows) or Terminal (macOS/Linux):

```bash
python --version
```

You should see Python 3.8 or higher. If not, download from [python.org](https://www.python.org/downloads/).

## Step 2: Navigate to Project Directory

```bash
cd c:\recognization
```

## Step 3: Install Dependencies

### Windows

```bash
# Install dependencies
pip install -r backend\requirements.txt
```

**If you encounter errors with dlib**:

1. Install Visual Studio Build Tools from: https://visualstudio.microsoft.com/downloads/
2. Install CMake:
   ```bash
   pip install cmake
   ```
3. Try again:
   ```bash
   pip install dlib
   pip install face-recognition
   ```

### macOS

```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install cmake
pip install -r backend/requirements.txt
```

### Linux (Ubuntu/Debian)

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install build-essential cmake
sudo apt-get install libopenblas-dev liblapack-dev
sudo apt-get install python3-dev python3-pip

# Install Python packages
pip3 install -r backend/requirements.txt
```

## Step 4: Test Camera

Verify your webcam is working:

```bash
python scripts\test_camera.py
```

You should see a live video feed. Press 'Q' to quit.

**If camera doesn't work**:
- Check if another app is using the camera
- Grant camera permissions to Python
- Try a different camera index in `backend/config.py`

## Step 5: Initialize Database

```bash
python scripts\init_db.py
```

This creates:
- Database file: `data/database.db`
- Directories: `data/residents/`, `data/snapshots/`

## Step 6: Add Your First Resident

### Option A: Using File System

1. Take a clear photo of yourself (front-facing, good lighting)
2. Save it as `data/residents/your_name.jpg`
3. Run: `python scripts\init_db.py`

### Option B: Using Admin Dashboard (After Starting Server)

1. Start the server (see Step 7)
2. Go to: http://localhost:5000/admin
3. Use the "Add New Resident" form

## Step 7: Start the Server

### Windows

Double-click `START_SERVER.bat` or run:

```bash
START_SERVER.bat
```

### macOS/Linux

```bash
python backend/app.py
```

You should see:

```
Smart Apartment Access Control System
======================================
Main Interface: http://localhost:5000
Admin Dashboard: http://localhost:5000/admin
======================================
```

## Step 8: Access the Application

Open your web browser and navigate to:

- **Main Monitor**: http://localhost:5000
- **Admin Dashboard**: http://localhost:5000/admin

## Step 9: Test the System

1. Stand in front of your webcam
2. You should see:
   - Green box around your face
   - Your name displayed
   - "Access Granted" message
3. Have someone not registered stand in front
4. You should see:
   - Red box around their face
   - "Unknown" label
   - "Access Denied" message
   - Alert notification

## Configuration (Optional)

Edit `backend/config.py` to customize:

### Adjust Face Recognition Sensitivity

```python
# Lower = stricter matching (fewer false positives)
# Higher = looser matching (fewer false negatives)
FACE_RECOGNITION_TOLERANCE = 0.6  # Default: 0.6
```

### Change Camera

```python
CAMERA_INDEX = 0  # Try 1, 2, etc. for external cameras
```

### Enable Email Alerts

```python
ENABLE_EMAIL_ALERTS = True
EMAIL_SENDER = 'your-email@gmail.com'
EMAIL_PASSWORD = 'your-app-password'  # Use App Password for Gmail
EMAIL_RECIPIENT = 'owner-email@gmail.com'
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
```

**For Gmail App Password**:
1. Go to Google Account settings
2. Security → 2-Step Verification
3. App passwords → Generate new password
4. Use that password in config

## Common Issues

### Issue: "No module named 'face_recognition'"

**Solution**: Install dependencies again:
```bash
pip install face-recognition
```

### Issue: "Camera not found"

**Solution**:
1. Check camera is connected
2. Close other apps using camera (Zoom, Teams, etc.)
3. Try different `CAMERA_INDEX` in config.py

### Issue: "No face detected" when adding resident

**Solution**:
- Use a clear, front-facing photo
- Ensure good lighting
- Only one face in the photo
- Face should be clearly visible (no sunglasses, masks)

### Issue: Face not recognized

**Solution**:
1. Add more photos of the same person
2. Increase `FACE_RECOGNITION_TOLERANCE` in config.py
3. Ensure good lighting when testing

### Issue: Server won't start

**Solution**:
1. Check if port 5000 is already in use
2. Try: `netstat -ano | findstr :5000` (Windows)
3. Kill the process or change port in `backend/app.py`

## Next Steps

1. **Add more residents**: Use the admin dashboard
2. **Review access logs**: Check who accessed and when
3. **Configure alerts**: Set up email notifications
4. **Customize UI**: Edit `frontend/style.css`
5. **Hardware integration**: Connect physical door lock (Raspberry Pi)

## Production Deployment (Advanced)

For production use:

1. Use a production WSGI server (Gunicorn, uWSGI)
2. Set up HTTPS with SSL certificate
3. Use PostgreSQL instead of SQLite
4. Add authentication for admin dashboard
5. Configure firewall rules
6. Set up backup for database

## Getting Help

If you encounter issues:

1. Check the troubleshooting section above
2. Review `README.md`
3. Check console output for error messages
4. Verify all dependencies are installed

---

**🎉 Congratulations! Your system is now ready to use.**
