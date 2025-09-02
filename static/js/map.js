// Global map variables
let map;
let markers = [];
let tripMap;
let tripMarkers = [];

// Initialize main search/results map
function initializeMap() {
    if (document.getElementById('map')) {
        map = L.map('map').setView([40.0, 0.0], 2);
        
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
            maxZoom: 18
        }).addTo(map);
        
        // Map control buttons
        document.getElementById('fit-all-markers')?.addEventListener('click', fitAllMarkers);
        document.getElementById('clear-map')?.addEventListener('click', clearMap);
    }
}

// Initialize trip planner map
function initializeTripMap() {
    if (document.getElementById('trip-map')) {
        tripMap = L.map('trip-map').setView([40.0, 0.0], 2);
        window.tripMap = tripMap; // Make globally accessible
        
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
            maxZoom: 18
        }).addTo(tripMap);
    }
}

// Add multiple locations to map
function addLocationsToMap(locations) {
    if (!map || !locations || locations.length === 0) return;
    
    // Clear existing markers
    clearMap();
    
    locations.forEach(location => {
        if (location.latitude && location.longitude) {
            const marker = L.marker([location.latitude, location.longitude])
                .addTo(map)
                .bindPopup(createLocationPopup(location));
            
            markers.push(marker);
        }
    });
    
    // Fit map to show all markers
    if (markers.length > 0) {
        fitAllMarkers();
    }
}

// Add trip locations to trip map
function addTripLocationsToMap(locations) {
    if (!tripMap || !locations || locations.length === 0) return;
    
    // Clear existing markers
    clearTripMap();
    
    locations.forEach((location, index) => {
        if (location.latitude && location.longitude) {
            // Create custom icon with number
            const customIcon = L.divIcon({
                html: `<div class="trip-marker">${index + 1}</div>`,
                className: 'custom-trip-marker',
                iconSize: [30, 30],
                iconAnchor: [15, 15]
            });
            
            const marker = L.marker([location.latitude, location.longitude], { icon: customIcon })
                .addTo(tripMap)
                .bindPopup(createTripLocationPopup(location, index + 1));
            
            tripMarkers.push(marker);
        }
    });
    
    // Fit map to show all markers
    if (tripMarkers.length > 0) {
        const group = new L.featureGroup(tripMarkers);
        tripMap.fitBounds(group.getBounds().pad(0.1));
    }
    
    // Store markers globally for access from template
    window.tripMarkers = tripMarkers;
}

// Create popup content for location
function createLocationPopup(location) {
    return `
        <div class="location-popup">
            <h6 class="fw-bold">${location.name}</h6>
            <p class="text-muted small mb-1">
                <i class="fas fa-map-pin me-1"></i>${location.city}, ${location.country}
            </p>
            <p class="small">${location.description}</p>
            ${location.visit_info ? `<p class="text-info small"><i class="fas fa-info-circle me-1"></i>${location.visit_info}</p>` : ''}
            <div class="d-flex gap-1 mt-2">
                <button class="btn btn-outline-primary btn-sm add-to-trip-popup" data-location='${JSON.stringify(location)}'>
                    <i class="fas fa-plus me-1"></i>Add to Trip
                </button>
                <button class="btn btn-outline-success btn-sm get-directions" data-lat="${location.latitude}" data-lng="${location.longitude}">
                    <i class="fas fa-directions me-1"></i>Directions
                </button>
            </div>
        </div>
    `;
}

// Create popup content for trip location
function createTripLocationPopup(location, order) {
    return `
        <div class="trip-location-popup">
            <div class="d-flex align-items-center mb-2">
                <span class="badge bg-primary me-2">${order}</span>
                <h6 class="fw-bold mb-0">${location.name}</h6>
            </div>
            <p class="text-muted small mb-1">
                <i class="fas fa-map-pin me-1"></i>${location.city}, ${location.country}
            </p>
            <p class="small">${location.description}</p>
            <div class="d-flex gap-1 mt-2">
                <button class="btn btn-outline-danger btn-sm remove-from-trip" data-location-id="${location.id}">
                    <i class="fas fa-times me-1"></i>Remove
                </button>
                <button class="btn btn-outline-success btn-sm get-directions" data-lat="${location.latitude}" data-lng="${location.longitude}">
                    <i class="fas fa-directions me-1"></i>Directions
                </button>
            </div>
        </div>
    `;
}

// Focus map on specific location
function focusMapLocation(lat, lng, name) {
    if (!map) return;
    
    map.setView([lat, lng], 15);
    
    // Find and open the marker popup
    markers.forEach(marker => {
        const markerPos = marker.getLatLng();
        if (Math.abs(markerPos.lat - lat) < 0.001 && Math.abs(markerPos.lng - lng) < 0.001) {
            marker.openPopup();
        }
    });
}

// Clear all markers from main map
function clearMap() {
    if (!map) return;
    
    markers.forEach(marker => map.removeLayer(marker));
    markers = [];
}

// Clear all markers from trip map
function clearTripMap() {
    if (!tripMap) return;
    
    tripMarkers.forEach(marker => tripMap.removeLayer(marker));
    tripMarkers = [];
    window.tripMarkers = [];
}

// Fit map to show all markers
function fitAllMarkers() {
    if (!map || markers.length === 0) return;
    
    if (markers.length === 1) {
        map.setView(markers[0].getLatLng(), 12);
    } else {
        const group = new L.featureGroup(markers);
        map.fitBounds(group.getBounds().pad(0.1));
    }
}

// Handle popup button clicks
document.addEventListener('click', function(e) {
    if (e.target.closest('.add-to-trip-popup')) {
        const btn = e.target.closest('.add-to-trip-popup');
        const location = JSON.parse(btn.dataset.location);
        addToTripFromPopup(location, btn);
    }
    
    if (e.target.closest('.get-directions')) {
        const btn = e.target.closest('.get-directions');
        const lat = btn.dataset.lat;
        const lng = btn.dataset.lng;
        openDirections(lat, lng);
    }
    
    if (e.target.closest('.remove-from-trip')) {
        const btn = e.target.closest('.remove-from-trip');
        const locationId = btn.dataset.locationId;
        removeFromTrip(locationId);
    }
});

// Add location to trip from popup
function addToTripFromPopup(location, button) {
    let trip = JSON.parse(localStorage.getItem('movieTrip') || '[]');
    
    if (trip.some(loc => loc.id === location.id)) {
        button.innerHTML = '<i class="fas fa-check me-1"></i>Already Added';
        button.classList.add('btn-success');
        return;
    }
    
    trip.push(location);
    localStorage.setItem('movieTrip', JSON.stringify(trip));
    
    button.innerHTML = '<i class="fas fa-check me-1"></i>Added!';
    button.classList.remove('btn-outline-primary');
    button.classList.add('btn-success');
    
    // Trigger trip update if on trip planner page
    if (typeof loadTripFromStorage === 'function') {
        setTimeout(loadTripFromStorage, 500);
    }
}

// Open directions to location
function openDirections(lat, lng) {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            function(position) {
                const userLat = position.coords.latitude;
                const userLng = position.coords.longitude;
                const url = `https://www.google.com/maps/dir/${userLat},${userLng}/${lat},${lng}`;
                window.open(url, '_blank');
            },
            function(error) {
                // Fallback: open directions without current location
                const url = `https://www.google.com/maps/dir//${lat},${lng}`;
                window.open(url, '_blank');
            }
        );
    } else {
        // Fallback: open directions without current location
        const url = `https://www.google.com/maps/dir//${lat},${lng}`;
        window.open(url, '_blank');
    }
}

// Remove location from trip
function removeFromTrip(locationId) {
    let trip = JSON.parse(localStorage.getItem('movieTrip') || '[]');
    trip = trip.filter(loc => loc.id !== locationId);
    localStorage.setItem('movieTrip', JSON.stringify(trip));
    
    // Trigger trip update
    if (typeof loadTripFromStorage === 'function') {
        loadTripFromStorage();
    }
}

// Add CSS for custom trip markers
const style = document.createElement('style');
style.textContent = `
    .trip-marker {
        background: #007bff;
        color: white;
        border-radius: 50%;
        width: 30px;
        height: 30px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        font-size: 12px;
        border: 2px solid white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    
    .custom-trip-marker {
        background: transparent;
    }
    
    .location-popup, .trip-location-popup {
        min-width: 200px;
    }
    
    .location-popup .btn, .trip-location-popup .btn {
        font-size: 0.75rem;
        padding: 0.25rem 0.5rem;
    }
`;
document.head.appendChild(style);
