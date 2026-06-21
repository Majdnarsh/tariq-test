document.addEventListener("DOMContentLoaded", () => {
    const mapElement = document.getElementById("map");
    if (!mapElement || typeof L === "undefined") return;

    const map = L.map("map", { zoomControl: true }).setView([33.8547, 35.8623], 9);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);

    const severityColors = {
        Low: "#219653",
        Medium: "#f2994a",
        High: "#d92d20"
    };

    const escapeHtml = (value) => String(value ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");

    const popupHtml = (report) => {
        const confidence = (Number(report.confidence) * 100).toFixed(1);
        const date = new Date(report.created_at).toLocaleString();
        return `
            <article class="map-popup">
                <img src="${escapeHtml(report.image_url)}" alt="Reported road damage">
                <div class="map-popup-body">
                    <span class="severity-badge severity-${escapeHtml(report.severity_level).toLowerCase()}">${escapeHtml(report.severity_level)}</span>
                    <h3>${escapeHtml(report.damage_type)}</h3>
                    <dl>
                        <div><dt>Confidence</dt><dd>${confidence}%</dd></div>
                        <div><dt>Status</dt><dd>${escapeHtml(report.status)}</dd></div>
                        <div><dt>Reported</dt><dd>${escapeHtml(date)}</dd></div>
                    </dl>
                </div>
            </article>`;
    };

    fetch("/reports")
        .then((response) => {
            if (!response.ok) throw new Error("Could not load reports");
            return response.json();
        })
        .then((reports) => {
            reports.forEach((report) => {
                const color = severityColors[report.severity_level] || "#667085";
                L.circleMarker([report.latitude, report.longitude], {
                    radius: 9,
                    color: "#ffffff",
                    weight: 3,
                    fillColor: color,
                    fillOpacity: 1
                }).addTo(map).bindPopup(popupHtml(report), { maxWidth: 300 });
            });
        })
        .catch((error) => console.error(error));

    let selectedMarker = null;
    const latitudeInput = document.getElementById("latitude");
    const longitudeInput = document.getElementById("longitude");
    const locationStatus = document.getElementById("location-status");

    map.on("click", (event) => {
        const { lat, lng } = event.latlng;
        latitudeInput.value = lat.toFixed(7);
        longitudeInput.value = lng.toFixed(7);
        locationStatus.textContent = `Selected: ${lat.toFixed(5)}, ${lng.toFixed(5)}`;

        if (selectedMarker) map.removeLayer(selectedMarker);
        selectedMarker = L.marker([lat, lng], { draggable: true }).addTo(map);
        selectedMarker.bindTooltip("Your selected location", { permanent: true, direction: "top" });

        selectedMarker.on("dragend", (dragEvent) => {
            const position = dragEvent.target.getLatLng();
            latitudeInput.value = position.lat.toFixed(7);
            longitudeInput.value = position.lng.toFixed(7);
            locationStatus.textContent = `Selected: ${position.lat.toFixed(5)}, ${position.lng.toFixed(5)}`;
        });
    });

    const fileInput = document.getElementById("image-input");
    const fileLabel = document.getElementById("file-label");
    fileInput.addEventListener("change", () => {
        fileLabel.textContent = fileInput.files[0]?.name || "Choose a road image";
    });
});

