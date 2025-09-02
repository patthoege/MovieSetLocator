from flask import render_template, request, jsonify, flash, redirect, url_for
from app import app
from models import data_manager
import requests
import os

@app.route('/')
def index():
    """Home page with search functionality"""
    return render_template('index.html')

@app.route('/search')
def search():
    """Search page with results"""
    query = request.args.get('q', '').strip()
    search_type = request.args.get('type', 'movie')  # movie or city
    
    results = []
    locations = []
    
    if query:
        if search_type == 'movie':
            results = data_manager.search_movies(query)
            # Get locations for the first movie if found
            if results:
                locations = data_manager.get_locations_for_movie(results[0].get('id'))
        else:  # search by city
            locations = data_manager.search_locations_by_city(query)
            # Get unique movies from these locations
            movie_ids = list(set(loc.get('movie_id') for loc in locations if loc.get('movie_id')))
            results = [data_manager.get_movie_by_id(mid) for mid in movie_ids if data_manager.get_movie_by_id(mid)]
    
    return render_template('search.html', 
                         query=query, 
                         search_type=search_type,
                         movies=results, 
                         locations=locations)

@app.route('/movie/<movie_id>')
def movie_details(movie_id):
    """Movie details page with locations"""
    movie = data_manager.get_movie_by_id(movie_id)
    if not movie:
        flash('Movie not found', 'error')
        return redirect(url_for('index'))
    
    locations = data_manager.get_locations_for_movie(movie_id)
    return render_template('search.html', 
                         movies=[movie], 
                         locations=locations,
                         movie_focus=True)

@app.route('/trip-planner')
def trip_planner():
    """Trip planning page"""
    return render_template('trip_planner.html')

@app.route('/suggest-location')
def suggest_location_form():
    """Suggestion form page"""
    return render_template('suggest_location.html')

@app.route('/suggest-location', methods=['POST'])
def submit_suggestion():
    """Handle suggestion submission"""
    try:
        suggestion = {
            'movie_title': request.form.get('movie_title', '').strip(),
            'location_name': request.form.get('location_name', '').strip(),
            'city': request.form.get('city', '').strip(),
            'country': request.form.get('country', '').strip(),
            'description': request.form.get('description', '').strip(),
            'submitted_by': request.form.get('email', '').strip(),
            'latitude': request.form.get('latitude'),
            'longitude': request.form.get('longitude')
        }
        
        # Validate required fields
        required_fields = ['movie_title', 'location_name', 'city']
        if not all(suggestion[field] for field in required_fields):
            flash('Please fill in all required fields', 'error')
            return redirect(url_for('suggest_location_form'))
        
        suggestion_id = data_manager.add_suggestion(suggestion)
        flash('Thank you for your suggestion! It will be reviewed and added if approved.', 'success')
        return redirect(url_for('index'))
    
    except Exception as e:
        app.logger.error(f"Error submitting suggestion: {e}")
        flash('An error occurred while submitting your suggestion. Please try again.', 'error')
        return redirect(url_for('suggest_location_form'))

@app.route('/api/locations/<movie_id>')
def api_locations(movie_id):
    """API endpoint to get locations for a movie"""
    locations = data_manager.get_locations_for_movie(movie_id)
    return jsonify(locations)

@app.route('/api/accommodation/<city>')
def api_accommodation(city):
    """API endpoint to get accommodation suggestions"""
    # This would integrate with booking APIs in production
    # For now, return some general suggestions
    suggestions = [
        {
            'name': f'Hotels in {city}',
            'type': 'hotel',
            'url': f'https://www.booking.com/searchresults.html?ss={city}',
            'description': 'Find hotels on Booking.com'
        },
        {
            'name': f'Airbnb in {city}',
            'type': 'apartment',
            'url': f'https://www.airbnb.com/s/{city}',
            'description': 'Find unique stays on Airbnb'
        }
    ]
    return jsonify(suggestions)

@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors"""
    return render_template('base.html', 
                         error_message='Page not found'), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return render_template('base.html', 
                         error_message='An internal error occurred'), 500
