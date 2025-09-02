// Trip management functions

// Load trip from localStorage and update UI
function loadTripFromStorage() {
    const trip = JSON.parse(localStorage.getItem('movieTrip') || '[]');
    updateTripUI(trip);
    
    if (typeof addTripLocationsToMap === 'function') {
        addTripLocationsToMap(trip);
    }
}

// Update trip UI elements
function updateTripUI(trip) {
    const locationCount = document.getElementById('location-count');
    const countryCount = document.getElementById('country-count');
    const movieCount = document.getElementById('movie-count');
    const tripLocations = document.getElementById('trip-locations');
    const emptyTrip = document.getElementById('empty-trip');
    const tripActions = document.getElementById('trip-actions');
    const tripStats = document.getElementById('trip-stats');
    
    // Update counters
    if (locationCount) locationCount.textContent = trip.length;
    if (countryCount) countryCount.textContent = getUniqueCountries(trip).length;
    if (movieCount) movieCount.textContent = getUniqueMovies(trip).length;
    
    // Update locations list
    if (tripLocations && emptyTrip) {
        if (trip.length === 0) {
            emptyTrip.style.display = 'block';
            if (tripActions) tripActions.style.display = 'none';
            if (tripStats) tripStats.style.display = 'none';
        } else {
            emptyTrip.style.display = 'none';
            if (tripActions) tripActions.style.display = 'block';
            if (tripStats) tripStats.style.display = 'block';
            
            tripLocations.innerHTML = trip.map((location, index) => 
                createTripLocationCard(location, index)
            ).join('');
            
            // Make locations sortable
            makeSortable();
        }
    }
    
    // Update route control
    const showRouteBtn = document.getElementById('show-route');
    if (showRouteBtn) {
        showRouteBtn.disabled = trip.length < 2;
    }
}

// Create trip location card HTML
function createTripLocationCard(location, index) {
    return `
        <div class="trip-location border-bottom" data-location-id="${location.id}" data-index="${index}">
            <div class="p-3">
                <div class="d-flex align-items-start">
                    <div class="drag-handle me-3 mt-1">
                        <i class="fas fa-grip-vertical"></i>
                    </div>
                    <div class="flex-grow-1">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <div>
                                <span class="badge bg-primary me-2">${index + 1}</span>
                                <h6 class="d-inline fw-bold">${location.name}</h6>
                            </div>
                            <button class="btn btn-outline-danger btn-sm remove-location" 
                                    data-location-id="${location.id}" 
                                    title="Remove from trip">
                                <i class="fas fa-times"></i>
                            </button>
                        </div>
                        <p class="text-muted small mb-2">
                            <i class="fas fa-map-pin me-1"></i>${location.city}, ${location.country}
                        </p>
                        <p class="small text-truncate mb-2">${location.description}</p>
                        ${location.visit_info ? `<p class="text-info small mb-2"><i class="fas fa-info-circle me-1"></i>${location.visit_info}</p>` : ''}
                        
                        <div class="d-flex gap-2 flex-wrap">
                            <button class="btn btn-outline-primary btn-sm focus-location" 
                                    data-lat="${location.latitude}" 
                                    data-lng="${location.longitude}"
                                    data-name="${location.name}">
                                <i class="fas fa-crosshairs me-1"></i>Focus
                            </button>
                            <button class="btn btn-outline-success btn-sm get-directions-trip" 
                                    data-lat="${location.latitude}" 
                                    data-lng="${location.longitude}">
                                <i class="fas fa-directions me-1"></i>Directions
                            </button>
                            <button class="btn btn-outline-info btn-sm find-accommodation-single" 
                                    data-city="${location.city}">
                                <i class="fas fa-bed me-1"></i>Hotels
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// Make trip locations sortable
function makeSortable() {
    const tripLocations = document.getElementById('trip-locations');
    if (!tripLocations) return;
    
    // Add event listeners for drag and drop
    const locationCards = tripLocations.querySelectorAll('.trip-location');
    locationCards.forEach(card => {
        card.draggable = true;
        card.addEventListener('dragstart', handleDragStart);
        card.addEventListener('dragover', handleDragOver);
        card.addEventListener('drop', handleDrop);
        card.addEventListener('dragend', handleDragEnd);
    });
}

// Drag and drop handlers
let draggedElement = null;

function handleDragStart(e) {
    draggedElement = this;
    this.classList.add('dragging');
    e.dataTransfer.effectAllowed = 'move';
}

function handleDragOver(e) {
    if (e.preventDefault) {
        e.preventDefault();
    }
    e.dataTransfer.dropEffect = 'move';
    return false;
}

function handleDrop(e) {
    if (e.stopPropagation) {
        e.stopPropagation();
    }
    
    if (draggedElement !== this) {
        const allCards = Array.from(document.querySelectorAll('.trip-location'));
        const draggedIndex = allCards.indexOf(draggedElement);
        const targetIndex = allCards.indexOf(this);
        
        // Reorder in localStorage
        let trip = JSON.parse(localStorage.getItem('movieTrip') || '[]');
        const draggedItem = trip.splice(draggedIndex, 1)[0];
        trip.splice(targetIndex, 0, draggedItem);
        localStorage.setItem('movieTrip', JSON.stringify(trip));
        
        // Refresh UI
        loadTripFromStorage();
    }
    
    return false;
}

function handleDragEnd(e) {
    this.classList.remove('dragging');
    draggedElement = null;
}

// Event listeners for trip actions
document.addEventListener('click', function(e) {
    if (e.target.closest('.remove-location')) {
        const btn = e.target.closest('.remove-location');
        const locationId = btn.dataset.locationId;
        removeLocationFromTrip(locationId);
    }
    
    if (e.target.closest('.focus-location')) {
        const btn = e.target.closest('.focus-location');
        const lat = parseFloat(btn.dataset.lat);
        const lng = parseFloat(btn.dataset.lng);
        const name = btn.dataset.name;
        focusTripLocation(lat, lng, name);
    }
    
    if (e.target.closest('.get-directions-trip')) {
        const btn = e.target.closest('.get-directions-trip');
        const lat = btn.dataset.lat;
        const lng = btn.dataset.lng;
        openDirections(lat, lng);
    }
    
    if (e.target.closest('.find-accommodation-single')) {
        const btn = e.target.closest('.find-accommodation-single');
        const city = btn.dataset.city;
        openAccommodationSearch(city);
    }
});

// Remove location from trip
function removeLocationFromTrip(locationId) {
    if (confirm('Remove this location from your trip?')) {
        let trip = JSON.parse(localStorage.getItem('movieTrip') || '[]');
        trip = trip.filter(loc => loc.id !== locationId);
        localStorage.setItem('movieTrip', JSON.stringify(trip));
        loadTripFromStorage();
    }
}

// Focus on location in trip map
function focusTripLocation(lat, lng, name) {
    if (window.tripMap) {
        window.tripMap.setView([lat, lng], 15);
        
        // Find and open the marker popup
        if (window.tripMarkers) {
            window.tripMarkers.forEach(marker => {
                const markerPos = marker.getLatLng();
                if (Math.abs(markerPos.lat - lat) < 0.001 && Math.abs(markerPos.lng - lng) < 0.001) {
                    marker.openPopup();
                }
            });
        }
    }
}

// Open accommodation search for city
function openAccommodationSearch(city) {
    const bookingUrl = `https://www.booking.com/searchresults.html?ss=${encodeURIComponent(city)}`;
    window.open(bookingUrl, '_blank');
}

// Utility functions
function getUniqueCountries(trip) {
    return [...new Set(trip.map(location => location.country))];
}

function getUniqueMovies(trip) {
    return [...new Set(trip.map(location => location.movie_id))];
}

// Calculate basic trip statistics
function calculateTripStats(trip) {
    if (trip.length < 2) {
        return { distance: 0, estimatedTime: 0 };
    }
    
    // Simple distance calculation (Haversine formula)
    let totalDistance = 0;
    for (let i = 0; i < trip.length - 1; i++) {
        const loc1 = trip[i];
        const loc2 = trip[i + 1];
        totalDistance += calculateDistance(
            loc1.latitude, loc1.longitude,
            loc2.latitude, loc2.longitude
        );
    }
    
    // Rough time estimate (assuming 60 km/h average speed)
    const estimatedTime = totalDistance / 60;
    
    return {
        distance: Math.round(totalDistance),
        estimatedTime: Math.round(estimatedTime * 10) / 10
    };
}

// Haversine formula for distance calculation
function calculateDistance(lat1, lon1, lat2, lon2) {
    const R = 6371; // Radius of the Earth in kilometers
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLon = (lon2 - lon1) * Math.PI / 180;
    const a = 
        Math.sin(dLat/2) * Math.sin(dLat/2) +
        Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
        Math.sin(dLon/2) * Math.sin(dLon/2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
    return R * c;
}

// Update trip statistics display
function updateTripStats(trip) {
    const stats = calculateTripStats(trip);
    const distanceEl = document.getElementById('total-distance');
    const timeEl = document.getElementById('estimated-time');
    
    if (distanceEl) {
        distanceEl.textContent = stats.distance > 0 ? `${stats.distance} km` : '-';
    }
    
    if (timeEl) {
        timeEl.textContent = stats.estimatedTime > 0 ? `${stats.estimatedTime} hrs` : '-';
    }
}

// Initialize trip stats update
document.addEventListener('DOMContentLoaded', function() {
    // Update stats when trip loads
    const originalUpdateTripUI = updateTripUI;
    updateTripUI = function(trip) {
        originalUpdateTripUI(trip);
        updateTripStats(trip);
    };
});
