document.addEventListener("DOMContentLoaded", function () {
    const mapElement = document.getElementById("map");
    if (!mapElement || typeof L === "undefined") return;

    const config = window.GEOSMART_CONFIG || {};
    const campusLat = Number(config.latitude);
    const campusLng = Number(config.longitude);
    const campusName = config.name || "Configured campus location";

    const map = L.map("map").setView([campusLat, campusLng], 17);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 20,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);

    L.marker([campusLat, campusLng]).addTo(map)
        .bindPopup(`<strong>${escapeMapText(campusName)}</strong><br>Campus reference point`)
        .openPopup();

    const status = document.getElementById("mapStatus");
    const locateButton = document.getElementById("locateMe");

    function locateMe() {
        if (!navigator.geolocation) {
            if (status) status.textContent = "Geolocation is not supported by this browser.";
            return;
        }
        if (status) status.textContent = "Finding your location...";
        navigator.geolocation.getCurrentPosition(position => {
            const point = [position.coords.latitude, position.coords.longitude];
            L.marker(point).addTo(map).bindPopup("Your current location");
            L.polyline([[campusLat, campusLng], point], {dashArray: "6 8"}).addTo(map);
            map.fitBounds([[campusLat, campusLng], point], {padding: [35, 35]});
            if (status) status.textContent = "Your current location is shown on the map.";
        }, () => {
            if (status) status.textContent = "Location permission denied or location unavailable.";
        }, {enableHighAccuracy: true, timeout: 15000});
    }

    if (locateButton) locateButton.addEventListener("click", locateMe);
    setTimeout(() => map.invalidateSize(), 100);
});

function escapeMapText(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[char]);
}
