async function markAttendance() {
    const message = document.getElementById("attendanceMessage");
    const button = document.getElementById("markAttendanceButton");
    if (!message) return;

    if (!navigator.geolocation) {
        message.textContent = "This browser does not support location services.";
        message.className = "message error";
        return;
    }

    message.textContent = "Requesting your current location...";
    message.className = "message";
    if (button) button.disabled = true;

    navigator.geolocation.getCurrentPosition(async (position) => {
        try {
            const response = await fetch("/api/attendance", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude
                })
            });
            const result = await response.json();
            message.textContent = result.message || "Attendance request completed.";
            message.className = response.ok ? "message success" : "message error";
            if (response.ok) loadAttendanceHistory();
        } catch (error) {
            message.textContent = "Could not connect to the server. Please try again.";
            message.className = "message error";
        } finally {
            if (button) button.disabled = false;
        }
    }, (error) => {
        const reason = error.code === 1 ? "Location permission was denied." :
            error.code === 2 ? "Your location is unavailable." : "Location request timed out.";
        message.textContent = reason + " Allow location access and try again.";
        message.className = "message error";
        if (button) button.disabled = false;
    }, {enableHighAccuracy: true, timeout: 15000, maximumAge: 0});
}

async function loadAttendanceHistory() {
    const body = document.getElementById("attendanceHistory");
    if (!body) return;
    try {
        const response = await fetch("/api/attendance");
        if (!response.ok) throw new Error("Could not load history");
        const data = await response.json();
        if (!data.records.length) {
            body.innerHTML = '<tr><td colspan="4">No attendance records yet.</td></tr>';
            return;
        }
        body.innerHTML = data.records.map(row =>
            `<tr><td>${escapeHtml(row.date)}</td><td>${escapeHtml(row.time)}</td><td>${escapeHtml(row.status)}</td><td>${Number(row.distance_from_campus_m).toFixed(0)} m</td></tr>`
        ).join("");
    } catch (error) {
        body.innerHTML = '<tr><td colspan="4">Unable to load attendance history.</td></tr>';
    }
}

function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[char]);
}

document.addEventListener("DOMContentLoaded", loadAttendanceHistory);
