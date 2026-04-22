# 🏢 Smart Apartment Access Control & Threat Detection System

A comprehensive web-based security application that uses facial recognition to manage resident access and monitor security threats in real-time.

## ✨ Features

- **🎥 Live Video Monitoring**: Real-time webcam feed with face detection
- **👤 Face Recognition**: Automatic identification of registered residents
- **🔐 Access Control**: Grant/deny access based on face recognition
- **⚠️ Threat Detection**: Detect and alert on unknown visitors
- **📊 Admin Dashboard**: Manage residents, view logs, and system statistics
- **📧 Alert System**: Email notifications for security events
- **💾 Access Logging**: Complete history of all access attempts
- **🎨 Premium UI**: Modern, responsive interface with glassmorphism design

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Face Recognition**: face_recognition library (dlib)
- **Computer Vision**: OpenCV
- **Database**: SQLite with SQLAlchemy
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Video Streaming**: MJPEG over HTTP

## 📋 Requirements

- Python 3.8 or higher
- Webcam
- Windows/Linux/macOS

## 🚀 Installation

### 1. Clone or Download the Project

```bash
cd c:\recognization
```

### 2. Install Python Dependencies

```bash
pip install -r backend\requirements.txt
```

**Note**: Installing `dlib` and `face_recognition` may take some time. On Windows, you may need to install Visual Studio Build Tools.

### 3. Initialize Database

```bash
python scripts\init_db.py
```

This will create the database and necessary directories.

## 👥 Adding Residents

### Method 1: Via Admin Dashboard (Recommended)

1. Start the server (see below)
2. Navigate to `http://localhost:5000/admin`
3. Use the "Add New Resident" form to upload photos

### Method 2: Via File System

1. Add clear face photos to `data/residents/` folder
2. Name files as: `firstname_lastname.jpg` (e.g., `john_doe.jpg`)
3. Run: `python scripts\init_db.py`

**Photo Guidelines**:
- Clear, front-facing photo
- Good lighting
- Only one face per image
- Recommended size: 640x480 or higher

## 🎮 Running the Application

### Option 1: Using Batch Script (Windows)

```bash
START_SERVER.bat
```

### Option 2: Manual Start

```bash
python backend\app.py
```

The application will be available at:
- **Main Monitor**: http://localhost:5000
- **Admin Dashboard**: http://localhost:5000/admin

## 📱 Usage

### Main Monitoring Interface

- View live camera feed with face detection
- See real-time access status (Granted/Denied)
- Monitor security alerts
- View recent alert history

### Admin Dashboard

- Add/remove residents
- View system statistics
- Browse access logs
- Filter logs by status (Granted/Denied)

## ⚙️ Configuration

Edit `backend/config.py` to customize:

```python
# Face recognition sensitivity (0.0-1.0, lower = stricter)
FACE_RECOGNITION_TOLERANCE = 0.6

# Camera settings
CAMERA_INDEX = 0  # Change if using external webcam

# Email alerts
ENABLE_EMAIL_ALERTS = True
EMAIL_SENDER = 'your-email@gmail.com'
EMAIL_RECIPIENT = 'owner-email@gmail.com'

# Hardware door lock (Raspberry Pi)
ENABLE_HARDWARE_LOCK = False
GPIO_LOCK_PIN = 17
```

## 🔧 Troubleshooting

### Camera Not Working

1. Run camera test: `python scripts\test_camera.py`
2. Check if another application is using the camera
3. Try changing `CAMERA_INDEX` in config.py

### Face Not Detected

- Ensure good lighting
- Face should be clearly visible and front-facing
- Try adjusting `FACE_RECOGNITION_TOLERANCE`

### Troubleshooting

### Camera Not Working / Server Crashes
- If the camera feed is black or the server crashes with `ERR_CONNECTION_REFUSED`:
  - Ensure no other application is using the webcam.
  - The server is configured to disable the Flask reloader (`use_reloader=False`) to prevent double-initialization of the camera. Do not enable it in `app.py`.
  - If issues persist, restart the server.

## Installation Issues (dlib/face_recognition)

**Windows**:
```bash
# Install Visual Studio Build Tools first
# Then install CMake
pip install cmake
pip install dlib
pip install face-recognition
```

**Linux**:
```bash
sudo apt-get install build-essential cmake
sudo apt-get install libopenblas-dev liblapack-dev
pip install dlib face-recognition
```

## 🔌 Hardware Integration (Optional)

To connect a physical door lock (e.g., via Raspberry Pi):

1. Set `ENABLE_HARDWARE_LOCK = True` in config.py
2. Connect relay module to GPIO pin (default: BCM 17)
3. Install RPi.GPIO: `pip install RPi.GPIO`

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/video_feed` | GET | MJPEG video stream |
| `/api/status` | GET | Current recognition status |
| `/api/residents` | GET | List all residents |
| `/api/residents` | POST | Add new resident |
| `/api/residents/<id>` | DELETE | Remove resident |
| `/api/access-logs` | GET | Access attempt logs |
| `/api/alerts` | GET | Security alerts |
| `/api/stats` | GET | System statistics |

## 🎨 Screenshots

The system features a premium dark theme with:
- Glassmorphism effects
- Smooth animations
- Real-time status updates
- Responsive design

## 🔒 Security Considerations

- Face recognition is not 100% accurate
- Use as part of a layered security approach
- Regularly review access logs
- Keep resident photos up to date
- Secure the admin dashboard in production

## 📝 License

This project is for educational and personal use.

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📧 Support

For issues or questions, please check the troubleshooting section above.

---

**Built with ❤️ using Python, Flask, and OpenCV**
