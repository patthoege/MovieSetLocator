import json
import os
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

# User model for authentication
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    profile_image_url = db.Column(db.String(255))
    theme_preference = db.Column(db.String(10), default='dark')  # 'light' or 'dark'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    favorite_locations = db.relationship('FavoriteLocation', backref='user', lazy=True, cascade='all, delete-orphan')
    visited_locations = db.relationship('VisitedLocation', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        """Get user's full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

# Favorite locations model
class FavoriteLocation(db.Model):
    __tablename__ = 'favorite_locations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    location_id = db.Column(db.String(50), nullable=False)  # Reference to JSON location ID
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Composite unique constraint
    __table_args__ = (db.UniqueConstraint('user_id', 'location_id', name='unique_user_favorite'),)

# Visited locations model
class VisitedLocation(db.Model):
    __tablename__ = 'visited_locations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    location_id = db.Column(db.String(50), nullable=False)  # Reference to JSON location ID
    visited_at = db.Column(db.DateTime, default=datetime.utcnow)
    rating = db.Column(db.Integer)  # 1-5 star rating
    notes = db.Column(db.Text)  # User notes about the visit
    
    # Composite unique constraint
    __table_args__ = (db.UniqueConstraint('user_id', 'location_id', name='unique_user_visited'),)

# User suggestions model (enhanced)
class LocationSuggestion(db.Model):
    __tablename__ = 'location_suggestions'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)  # Can be anonymous
    movie_title = db.Column(db.String(200), nullable=False)
    location_name = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(100))
    description = db.Column(db.Text)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    submitted_by = db.Column(db.String(120))  # Email
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime)
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

class DataManager:
    """Handles all data operations using JSON files (keeping for backward compatibility)"""
    
    def __init__(self):
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)
        self._initialize_data_files()
    
    def _initialize_data_files(self):
        """Initialize JSON files with empty data if they don't exist"""
        files = {
            'movies.json': [],
            'locations.json': [],
            'suggestions.json': []
        }
        
        for filename, default_data in files.items():
            filepath = os.path.join(self.data_dir, filename)
            if not os.path.exists(filepath):
                with open(filepath, 'w') as f:
                    json.dump(default_data, f, indent=2)
    
    def _load_json(self, filename: str) -> List[Dict]:
        """Load data from JSON file"""
        filepath = os.path.join(self.data_dir, filename)
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_json(self, filename: str, data: List[Dict]):
        """Save data to JSON file"""
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_movies(self) -> List[Dict]:
        """Get all movies"""
        return self._load_json('movies.json')
    
    def get_locations(self) -> List[Dict]:
        """Get all locations"""
        return self._load_json('locations.json')
    
    def get_suggestions(self) -> List[Dict]:
        """Get all suggestions"""
        return self._load_json('suggestions.json')
    
    def search_movies(self, query: str) -> List[Dict]:
        """Search movies by title"""
        movies = self.get_movies()
        query_lower = query.lower()
        return [movie for movie in movies 
                if query_lower in movie.get('title', '').lower() or
                   query_lower in movie.get('type', '').lower()]
    
    def search_locations_by_city(self, city: str) -> List[Dict]:
        """Search locations by city"""
        locations = self.get_locations()
        city_lower = city.lower()
        return [location for location in locations
                if city_lower in location.get('city', '').lower()]
    
    def get_locations_for_movie(self, movie_id: str) -> List[Dict]:
        """Get locations for a specific movie"""
        locations = self.get_locations()
        return [location for location in locations
                if location.get('movie_id') == movie_id]
    
    def add_suggestion(self, suggestion: Dict) -> str:
        """Add a new suggestion"""
        suggestions = self.get_suggestions()
        suggestion_id = str(uuid.uuid4())
        suggestion.update({
            'id': suggestion_id,
            'created_at': datetime.now().isoformat(),
            'status': 'pending'
        })
        suggestions.append(suggestion)
        self._save_json('suggestions.json', suggestions)
        return suggestion_id
    
    def get_movie_by_id(self, movie_id: str) -> Optional[Dict]:
        """Get a movie by ID"""
        movies = self.get_movies()
        for movie in movies:
            if movie.get('id') == movie_id:
                return movie
        return None
    
    def get_location_by_id(self, location_id: str) -> Optional[Dict]:
        """Get a location by ID"""
        locations = self.get_locations()
        for location in locations:
            if location.get('id') == location_id:
                return location
        return None

# Global data manager instance
data_manager = DataManager()
