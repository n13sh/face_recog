// Real-time status updates and UI management

let lastStatus = null;

// Update status from backend
async function updateStatus() {
    try {
        const response = await fetch('/api/status');
        const status = await response.json();
        
        // Only update if status changed
        if (JSON.stringify(status) !== JSON.stringify(lastStatus)) {
            displayStatus(status);
            lastStatus = status;
        }
    } catch (error) {
        console.error('Error fetching status:', error);
    }
}

// Display status on UI
function displayStatus(status) {
    const statusCard = document.getElementById('statusCard');
    const statusIcon = document.getElementById('statusIcon');
    const statusMessage = document.getElementById('statusMessage');
    const statusTimestamp = document.getElementById('statusTimestamp');
    
    // Remove all status classes
    statusCard.className = 'status-card';
    
    // Format timestamp
    const time = new Date(status.timestamp).toLocaleTimeString();
    
    // Update based on status type
    switch (status.type) {
        case 'granted':
            statusCard.classList.add('status-granted', 'active');
            statusIcon.textContent = '✅';
            statusMessage.textContent = status.message;
            statusTimestamp.textContent = `Access granted at ${time}`;
            break;
            
        case 'denied':
            statusCard.classList.add('status-denied', 'active');
            statusIcon.textContent = '❌';
            statusMessage.textContent = status.message;
            statusTimestamp.textContent = `Access denied at ${time}`;
            break;
            
        case 'alert':
            statusCard.classList.add('status-alert', 'active');
            statusIcon.textContent = '⚠️';
            statusMessage.textContent = status.message;
            statusTimestamp.textContent = `Alert triggered at ${time}`;
            playAlertSound();
            break;
            
        default: // idle
            statusCard.classList.add('status-idle');
            statusIcon.textContent = '🔒';
            statusMessage.textContent = status.message;
            statusTimestamp.textContent = 'Monitoring active';
    }
}

// Load recent alerts
async function loadAlerts() {
    try {
        const response = await fetch('/api/alerts?limit=5');
        const alerts = await response.json();
        
        const alertsList = document.getElementById('alertsList');
        
        if (alerts.length === 0) {
            alertsList.innerHTML = '<p style="color: var(--text-secondary); text-align: center;">No recent alerts</p>';
            return;
        }
        
        alertsList.innerHTML = alerts.map(alert => {
            const time = new Date(alert.timestamp).toLocaleString();
            const icon = alert.alert_type === 'stranger_detected' ? '👤' : '⚠️';
            
            return `
                <div class="alert-item">
                    <div class="alert-icon">${icon}</div>
                    <div class="alert-content">
                        <div class="alert-title">${alert.description}</div>
                        <div class="alert-time">${time}</div>
                    </div>
                </div>
            `;
        }).join('');
    } catch (error) {
        console.error('Error loading alerts:', error);
    }
}

// Play alert sound (optional)
function playAlertSound() {
    // You can add an audio element and play it here
    // const audio = new Audio('/static/alert.mp3');
    // audio.play();
}

// Handle video feed errors
function setupVideoFeed() {
    const videoFeed = document.getElementById('videoFeed');
    
    videoFeed.onerror = function() {
        console.error('Video feed error');
        // You could show an error message here
    };
}

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    setupVideoFeed();
    
    // Initial load
    updateStatus();
    loadAlerts();
    
    // Poll for updates every 500ms
    setInterval(updateStatus, 500);
    
    // Reload alerts every 10 seconds
    setInterval(loadAlerts, 10000);
});
