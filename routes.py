from flask import render_template, request, jsonify, flash, redirect, url_for, session
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db
from models import data_manager, User, FavoriteLocation, VisitedLocation, LocationSuggestion
from forms import LoginForm, RegisterForm, ProfileForm, VisitLocationForm, SuggestionForm
from omdb_service import omdb_service
import requests
import os
from datetime import datetime

@app.route('/')
def index():
    """Home page with search functionality"""
    return render_template('index.html')

@app.route('/search')
def search():
    """Search page with results using OMDb API"""
    query = request.args.get('q', '').strip()
    search_type = request.args.get('type', 'movie')  # movie or city
    
    results = []
    locations = []
    
    if query:
        if search_type == 'movie':
            # Search for movies using OMDb API
            if omdb_service:
                results = omdb_service.search_movies(query, 'movie')
                # Also search for series
                series_results = omdb_service.search_movies(query, 'series')
                results.extend(series_results)
            else:
                # Fallback to JSON data if OMDb service is unavailable
                results = data_manager.search_movies(query)
                # Get locations for the first movie if found
                if results:
                    movie_id = results[0].get('id')
                    if movie_id:
                        locations = data_manager.get_locations_for_movie(movie_id)
        else:  # search by city
            locations = data_manager.search_locations_by_city(query)
            # Get unique movies from these locations
            movie_ids = list(set(loc.get('movie_id') for loc in locations if loc.get('movie_id')))
            results = []
            for mid in movie_ids:
                if mid:
                    movie = data_manager.get_movie_by_id(mid)
                    if movie:
                        results.append(movie)
    
    return render_template('search.html', 
                         query=query, 
                         search_type=search_type,
                         movies=results, 
                         locations=locations)

@app.route('/movie/<movie_id>')
def movie_details(movie_id):
    """Movie details page with locations using OMDb API"""
    movie = None
    
    # Try to get movie details from OMDb API first
    if omdb_service:
        movie = omdb_service.get_movie_details(movie_id)
    
    # Fallback to JSON data if OMDb fails
    if not movie:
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

# Authentication Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        # Try to find user by username or email
        user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.username.data)
        ).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.get_full_name()}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Invalid username/email or password', 'error')
    
    return render_template('auth/login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data
        )
        user.set_password(form.password.data)
        
        try:
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Registration error: {e}")
            flash('An error occurred during registration. Please try again.', 'error')
    
    return render_template('auth/register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    favorite_locations = []
    visited_locations = []
    
    # Get favorite location details
    for fav in current_user.favorite_locations:
        location_data = data_manager.get_location_by_id(fav.location_id)
        if location_data:
            location_data['favorited_at'] = fav.added_at
            favorite_locations.append(location_data)
    
    # Get visited location details
    for visit in current_user.visited_locations:
        location_data = data_manager.get_location_by_id(visit.location_id)
        if location_data:
            location_data['visited_at'] = visit.visited_at
            location_data['rating'] = visit.rating
            location_data['notes'] = visit.notes
            visited_locations.append(location_data)
    
    return render_template('auth/profile.html', 
                         favorite_locations=favorite_locations,
                         visited_locations=visited_locations)

@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user profile"""
    form = ProfileForm(
        original_username=current_user.username,
        original_email=current_user.email
    )
    
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.email = form.email.data
        current_user.first_name = form.first_name.data
        current_user.last_name = form.last_name.data
        current_user.theme_preference = form.theme_preference.data
        current_user.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('profile'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Profile update error: {e}")
            flash('An error occurred while updating your profile.', 'error')
    
    elif request.method == 'GET':
        form.username.data = current_user.username
        form.email.data = current_user.email
        form.first_name.data = current_user.first_name
        form.last_name.data = current_user.last_name
        form.theme_preference.data = current_user.theme_preference
    
    return render_template('auth/edit_profile.html', form=form)

# Location interaction routes
@app.route('/api/favorite/<location_id>', methods=['POST', 'DELETE'])
@login_required
def toggle_favorite(location_id):
    """Add or remove location from favorites"""
    try:
        if request.method == 'POST':
            # Add to favorites
            existing = FavoriteLocation.query.filter_by(
                user_id=current_user.id, 
                location_id=location_id
            ).first()
            
            if not existing:
                favorite = FavoriteLocation(user_id=current_user.id, location_id=location_id)
                db.session.add(favorite)
                db.session.commit()
                return jsonify({'status': 'added', 'message': 'Added to favorites'})
            else:
                return jsonify({'status': 'exists', 'message': 'Already in favorites'})
        
        else:  # DELETE
            favorite = FavoriteLocation.query.filter_by(
                user_id=current_user.id, 
                location_id=location_id
            ).first()
            
            if favorite:
                db.session.delete(favorite)
                db.session.commit()
                return jsonify({'status': 'removed', 'message': 'Removed from favorites'})
            else:
                return jsonify({'status': 'not_found', 'message': 'Not in favorites'})
    
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Favorite toggle error: {e}")
        return jsonify({'status': 'error', 'message': 'An error occurred'}), 500

@app.route('/api/visit/<location_id>', methods=['POST'])
@login_required
def mark_visited(location_id):
    """Mark location as visited"""
    try:
        existing = VisitedLocation.query.filter_by(
            user_id=current_user.id, 
            location_id=location_id
        ).first()
        
        if not existing:
            rating = request.json.get('rating') if request.json else None
            notes = request.json.get('notes', '') if request.json else ''
            
            visited = VisitedLocation(
                user_id=current_user.id, 
                location_id=location_id,
                rating=rating,
                notes=notes
            )
            db.session.add(visited)
            db.session.commit()
            return jsonify({'status': 'added', 'message': 'Marked as visited'})
        else:
            return jsonify({'status': 'exists', 'message': 'Already marked as visited'})
    
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Visit marking error: {e}")
        return jsonify({'status': 'error', 'message': 'An error occurred'}), 500

@app.route('/api/user/theme', methods=['POST'])
@login_required
def update_theme():
    """Update user theme preference"""
    try:
        theme = request.json.get('theme')
        if theme in ['light', 'dark']:
            current_user.theme_preference = theme
            db.session.commit()
            return jsonify({'status': 'success', 'theme': theme})
        else:
            return jsonify({'status': 'error', 'message': 'Invalid theme'}), 400
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Theme update error: {e}")
        return jsonify({'status': 'error', 'message': 'An error occurred'}), 500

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
