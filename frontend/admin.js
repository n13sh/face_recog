// Admin Dashboard JavaScript

let currentFilter = 'all';

// Load statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();

        document.getElementById('totalResidents').textContent = stats.total_residents;
        document.getElementById('grantedToday').textContent = stats.granted_today;
        document.getElementById('deniedToday').textContent = stats.denied_today;
        document.getElementById('unresolvedAlerts').textContent = stats.unresolved_alerts;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load residents list
async function loadResidents() {
    try {
        const response = await fetch('/api/residents');
        const residents = await response.json();

        const residentsList = document.getElementById('residentsList');

        if (residents.length === 0) {
            residentsList.innerHTML = '<p style="color: var(--text-secondary); text-align: center;">No residents registered yet</p>';
            return;
        }

        residentsList.innerHTML = residents.map(resident => `
            <div class="resident-item">
                <img src="/residents/${resident.image_path.split('\\\\').pop().split('/').pop()}" 
                     alt="${resident.name}" 
                     class="resident-avatar"
                     onerror="this.src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22100%22 height=%22100%22><text x=%2250%%22 y=%2250%%22 font-size=%2240%22 text-anchor=%22middle%22 dy=%22.3em%22>👤</text></svg>'">
                <div class="resident-info">
                    <div class="resident-name">${resident.name}</div>
                    <div class="resident-mobile">${resident.mobile || 'No mobile'}</div>
                </div>
                <div class="resident-actions">
                    <button class="btn btn-danger" onclick="deleteResident(${resident.id}, '${resident.name}')" style="padding: 5px 10px; font-size: 0.8rem;">
                        🗑️ Remove
                    </button>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading residents:', error);
    }
}

// Load access logs
async function loadAccessLogs(filter = 'all') {
    try {
        let url = '/api/access-logs?limit=50';
        if (filter !== 'all') {
            url += `&status=${filter}`;
        }

        const response = await fetch(url);
        const logs = await response.json();

        const logsList = document.getElementById('accessLogs');

        if (logs.length === 0) {
            logsList.innerHTML = '<p style="color: var(--text-secondary); text-align: center;">No access logs found</p>';
            return;
        }

        logsList.innerHTML = logs.map(log => {
            const time = new Date(log.timestamp).toLocaleString();
            const icon = log.status === 'granted' ? '✅' : '❌';

            return `
                <div class="log-item ${log.status}">
                    <div class="log-icon">${icon}</div>
                    <div class="log-content">
                        <div class="log-name">${log.resident_name}</div>
                        <div class="log-time">${time}</div>
                    </div>
                    <div class="log-status ${log.status}">${log.status.toUpperCase()}</div>
                </div>
            `;
        }).join('');
    } catch (error) {
        console.error('Error loading access logs:', error);
    }
}

// Add resident form handler
document.getElementById('addResidentForm').addEventListener('submit', async function (e) {
    e.preventDefault();

    const formData = new FormData(this);
    const submitBtn = this.querySelector('button[type="submit"]');
    const messageDiv = document.getElementById('formMessage');

    // Disable submit button
    submitBtn.disabled = true;
    submitBtn.textContent = 'Adding...';

    try {
        const response = await fetch('/api/residents', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            // Success
            messageDiv.className = 'form-message success';
            messageDiv.textContent = '✅ ' + result.message;

            // Reset form
            this.reset();
            document.getElementById('imagePreview').innerHTML = '';

            // Reload residents list and stats
            loadResidents();
            loadStats();

            // Clear message after 3 seconds
            setTimeout(() => {
                messageDiv.style.display = 'none';
            }, 3000);
        } else {
            // Error
            messageDiv.className = 'form-message error';
            messageDiv.textContent = '❌ ' + result.error;
        }
    } catch (error) {
        messageDiv.className = 'form-message error';
        messageDiv.textContent = '❌ Failed to add resident: ' + error.message;
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Add Resident';
    }
});

// Image preview
document.getElementById('residentImage').addEventListener('change', function (e) {
    const file = e.target.files[0];
    const preview = document.getElementById('imagePreview');

    if (file) {
        const reader = new FileReader();
        reader.onload = function (e) {
            preview.innerHTML = `<img src="${e.target.result}" alt="Preview">`;
        };
        reader.readAsDataURL(file);
    } else {
        preview.innerHTML = '';
    }
});

// Delete resident
async function deleteResident(id, name) {
    if (!confirm(`Are you sure you want to remove ${name}?`)) {
        return;
    }

    try {
        const response = await fetch(`/api/residents/${id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadResidents();
            loadStats();
        } else {
            alert('Failed to remove resident');
        }
    } catch (error) {
        console.error('Error deleting resident:', error);
        alert('Failed to remove resident');
    }
}

// Filter buttons
document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', function () {
        // Update active state
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        this.classList.add('active');

        // Load logs with filter
        const filter = this.dataset.filter;
        currentFilter = filter;
        loadAccessLogs(filter);
    });
});

// Initialize
document.addEventListener('DOMContentLoaded', function () {
    loadStats();
    loadResidents();
    loadAccessLogs();

    // Refresh data every 5 seconds
    setInterval(() => {
        loadStats();
        loadAccessLogs(currentFilter);
    }, 5000);

    // Refresh residents every 30 seconds
    setInterval(loadResidents, 30000);
});
