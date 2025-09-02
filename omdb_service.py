import os
import requests
from typing import Dict, List, Optional
import logging

class OMDbService:
    """Service to interact with the OMDb API for movie and TV series data"""
    
    def __init__(self):
        self.api_key = os.environ.get('OMDB_API_KEY')
        self.base_url = 'http://www.omdbapi.com/'
        
        if not self.api_key:
            raise ValueError("OMDB_API_KEY environment variable is required")
    
    def search_movies(self, query: str, search_type: str = 'movie') -> List[Dict]:
        """Search for movies/series using OMDb API"""
        try:
            # Search for multiple results
            params = {
                'apikey': self.api_key,
                's': query,
                'type': search_type if search_type in ['movie', 'series'] else None
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('Response') == 'True' and 'Search' in data:
                movies = []
                for item in data['Search'][:10]:  # Limit to 10 results
                    # Get detailed info for each movie
                    detailed_movie = self.get_movie_details(item['imdbID'])
                    if detailed_movie:
                        movies.append(detailed_movie)
                
                return movies
            else:
                logging.warning(f"OMDb search failed: {data.get('Error', 'Unknown error')}")
                return []
                
        except requests.RequestException as e:
            logging.error(f"Error searching OMDb: {e}")
            return []
        except Exception as e:
            logging.error(f"Unexpected error in OMDb search: {e}")
            return []
    
    def get_movie_details(self, imdb_id: str) -> Optional[Dict]:
        """Get detailed movie information by IMDb ID"""
        try:
            params = {
                'apikey': self.api_key,
                'i': imdb_id,
                'plot': 'full'
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('Response') == 'True':
                # Transform OMDb data to our format
                return self._transform_omdb_data(data)
            else:
                logging.warning(f"OMDb details failed for {imdb_id}: {data.get('Error', 'Unknown error')}")
                return None
                
        except requests.RequestException as e:
            logging.error(f"Error fetching movie details from OMDb: {e}")
            return None
        except Exception as e:
            logging.error(f"Unexpected error fetching movie details: {e}")
            return None
    
    def _transform_omdb_data(self, omdb_data: Dict) -> Dict:
        """Transform OMDb API response to our internal format"""
        return {
            'id': omdb_data.get('imdbID'),
            'title': omdb_data.get('Title', ''),
            'year': omdb_data.get('Year', ''),
            'type': omdb_data.get('Type', 'movie'),
            'director': omdb_data.get('Director', 'N/A'),
            'cast': omdb_data.get('Actors', '').split(', ') if omdb_data.get('Actors') else [],
            'genre': omdb_data.get('Genre', '').split(', ') if omdb_data.get('Genre') else [],
            'description': omdb_data.get('Plot', ''),
            'rating': omdb_data.get('imdbRating', 'N/A'),
            'runtime': omdb_data.get('Runtime', 'N/A'),
            'poster': omdb_data.get('Poster', ''),
            'released': omdb_data.get('Released', ''),
            'country': omdb_data.get('Country', ''),
            'language': omdb_data.get('Language', ''),
            'awards': omdb_data.get('Awards', ''),
            'box_office': omdb_data.get('BoxOffice', 'N/A'),
            'production': omdb_data.get('Production', 'N/A'),
            'writer': omdb_data.get('Writer', 'N/A'),
            'metascore': omdb_data.get('Metascore', 'N/A'),
            'imdb_votes': omdb_data.get('imdbVotes', 'N/A'),
            'dvd': omdb_data.get('DVD', 'N/A'),
            'website': omdb_data.get('Website', 'N/A')
        }
    
    def search_by_title(self, title: str) -> Optional[Dict]:
        """Search for a specific movie by exact title"""
        try:
            params = {
                'apikey': self.api_key,
                't': title,
                'plot': 'full'
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('Response') == 'True':
                return self._transform_omdb_data(data)
            else:
                logging.warning(f"OMDb title search failed for '{title}': {data.get('Error', 'Unknown error')}")
                return None
                
        except requests.RequestException as e:
            logging.error(f"Error searching OMDb by title: {e}")
            return None
        except Exception as e:
            logging.error(f"Unexpected error searching by title: {e}")
            return None

# Global OMDb service instance
try:
    omdb_service = OMDbService()
except ValueError as e:
    logging.error(f"Failed to initialize OMDb service: {e}")
    omdb_service = None