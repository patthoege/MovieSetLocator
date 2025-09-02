import json
import os
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime

class DataManager:
    """Handles all data operations using JSON files"""
    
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

# Global data manager instance
data_manager = DataManager()
