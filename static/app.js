let map;
let clickMarker = null;

// Initialize Leaflet Map on DOM Load
document.addEventListener("DOMContentLoaded", () => {
    // Center map on Java Island, Indonesia
    map = L.map('map').setView([-6.5000, 110.0000], 7);

    // Load CartoDB Dark Matter tiles
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);

    // Fetch and plot static map overlays (stations & hazard zones)
    loadMapOverlays();

    // Map click listener to trigger assessment
    map.on('click', (e) => {
        const lat = e.latlng.lat;
        const lng = e.latlng.lng;

        // Check if coordinates fit roughly inside Indonesian bounds
        if (lat < -11.0 || lat > 6.0 || lng < 95.0 || lng > 141.0) {
            alert("Coordinates are outside Indonesia boundary parameters.");
            return;
        }

        // Set form coordinates
        document.getElementById("latitude").value = lat.toFixed(4);
        document.getElementById("longitude").value = lng.toFixed(4);

        // Run assessment
        runAssessment(lat, lng);
    });
});

async function loadMapOverlays() {
    try {
        // 1. Fetch and Draw Weather Stations
        const stationsRes = await fetch('/api/stations');
        if (stationsRes.ok) {
            const stations = await stationsRes.ok ? await stationsRes.json() : [];
            stations.forEach(st => {
                // Circle marker for stations
                L.circleMarker([st.lat, st.lon], {
                    radius: 7,
                    fillColor: '#3B82F6', // Blue
                    color: '#F8FAFC',
                    weight: 1.5,
                    fillOpacity: 0.8
                })
                .addTo(map)
                .bindPopup(`<b>${st.name}</b><br>Elevation: ${st.elevation}m<br>CVI Baseline: ${st.cvi_baseline}`);
            });
        }

        // 2. Fetch and Draw Flood Hazard Polygons
        const hazardsRes = await fetch('/api/hazards');
        if (hazardsRes.ok) {
            const hazards = await hazardsRes.json();
            Object.keys(hazards).forEach(name => {
                const polygonCoords = hazards[name];
                L.polygon(polygonCoords, {
                    color: '#EF4444', // Red border
                    fillColor: '#EF4444',
                    fillOpacity: 0.15,
                    weight: 1.5
                })
                .addTo(map)
                .bindPopup(`<b>Hazard Zone: ${name}</b><br>Critical flood risk risk tier.`);
            });
        }

    } catch (err) {
        console.error("Failed loading overlays:", err);
    }
}

// Handle Coordinate Form Submission
function handleCoordinateSubmit(event) {
    event.preventDefault();
    const lat = parseFloat(document.getElementById("latitude").value);
    const lng = parseFloat(document.getElementById("longitude").value);
    runAssessment(lat, lng);
}

// Run Localized Coordinate CVI Assessment
async function runAssessment(lat, lng) {
    try {
        const response = await fetch('/api/assess-risk', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ latitude: lat, longitude: lng })
        });

        if (!response.ok) throw new Error("Failed to assess climate vulnerability.");
        const result = await response.json();

        // 1. Update Sidebar UI panels
        document.getElementById("results-placeholder").classList.add("hidden");
        document.getElementById("results-panel").classList.remove("hidden");

        const cviVal = document.getElementById("cvi-value");
        cviVal.innerText = result.cvi_score;
        cviVal.style.color = result.color;

        const cviRating = document.getElementById("cvi-rating");
        cviRating.innerText = result.risk_rating;
        cviRating.style.color = result.color;

        document.getElementById("elev-val").innerText = `${result.estimated_elevation_m.toFixed(1)} m`;
        document.getElementById("subsidence-val").innerText = `${result.subsidence_rate_cm_yr.toFixed(1)} cm/yr`;
        document.getElementById("station-val").innerText = result.nearest_station;

        // Populate mitigations list
        const listContainer = document.getElementById("mitigations-list");
        listContainer.innerHTML = '';
        result.mitigations.forEach(tip => {
            const li = document.createElement("li");
            li.className = "mb-1 text-slate-400";
            li.innerText = tip;
            listContainer.appendChild(li);
        });

        // 2. Place/Update Marker on Map
        if (clickMarker) {
            clickMarker.setLatLng([lat, lng]);
        } else {
            clickMarker = L.marker([lat, lng]).addTo(map);
        }

        // Pan map smoothly to the location
        map.panTo([lat, lng]);

        // Draw popup on marker
        clickMarker.bindPopup(`
            <div class="text-xs font-semibold p-1">
                <span class="text-slate-400 uppercase tracking-wider block">Local Assessment</span>
                <span class="text-sm font-bold block" style="color: ${result.color};">${result.risk_rating} (CVI: ${result.cvi_score})</span>
                <span class="text-slate-400 block">Elevation: ${result.estimated_elevation_m}m</span>
                <span class="text-slate-400 block">Subsidence: ${result.subsidence_rate_cm_yr}cm/yr</span>
            </div>
        `).openPopup();

    } catch (err) {
        alert("Risk assessment error: " + err.message);
    }
}
