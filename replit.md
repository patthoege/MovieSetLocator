# Movie Location Finder Web App

## Overview

A Flask-based web application that helps users discover and explore filming locations from movies and TV series. Users can search for locations by movie title or city, view them on interactive maps, plan trips by organizing locations into custom itineraries, and suggest new filming locations. The app features a responsive dark theme interface with map integration for visualizing and planning movie location visits.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Structure
- **Flask Backend**: Simple Python web framework serving as the main application server
- **JSON File Storage**: Lightweight data persistence using JSON files instead of a traditional database
- **Template-Based Frontend**: Server-side rendering with Jinja2 templates and Bootstrap for responsive UI
- **Client-Side Interactivity**: JavaScript for map functionality, trip planning, and dynamic user interactions

### Data Management
- **OMDb API Integration**: Now uses the OMDb API for real-time movie and TV series data with comprehensive metadata
- **Hybrid Storage**: 
  - Movie/Series data: Fetched from OMDb API with detailed information (ratings, cast, posters, etc.)
  - Filming locations: Still managed via JSON files for custom location database
  - User suggestions: Stored in PostgreSQL database for moderation system
- **Data Models**: 
  - Movies/Series: Real-time data from OMDb including ratings, posters, cast, runtime
  - Filming locations: Custom database with geographic coordinates and visit information
  - User data: PostgreSQL models for authentication, favorites, and visited locations

### Frontend Architecture
- **Bootstrap Framework**: Dark theme responsive design with custom CSS overlays
- **Leaflet Maps**: Interactive mapping using OpenStreetMap tiles for location visualization
- **Trip Planning**: Client-side trip management with localStorage persistence and drag-and-drop reordering
- **Progressive Enhancement**: Core functionality works without JavaScript, enhanced with interactive features

### API Design
- **RESTful Routes**: Flask routes following REST conventions for search, location details, and trip management
- **Template Rendering**: Server-side HTML generation with data passed to templates
- **JSON Responses**: API endpoints return JSON data for AJAX requests from frontend JavaScript

### Security Considerations
- **CORS Enabled**: Cross-origin requests allowed for external API integration potential
- **Session Management**: Flask sessions configured with secret key for future authentication features
- **Input Validation**: Form validation on both client and server sides

## External Dependencies

### Core Framework Dependencies
- **Flask**: Python web framework for backend application logic
- **Flask-CORS**: Cross-origin resource sharing support for API calls
- **Jinja2**: Template engine for server-side HTML rendering (included with Flask)

### Frontend Libraries
- **Bootstrap 5**: UI framework with dark theme for responsive design
- **Leaflet**: Open-source JavaScript library for interactive maps
- **OpenStreetMap**: Tile provider for map data (free alternative to Google Maps)
- **Font Awesome**: Icon library for consistent UI iconography

### Development Tools
- **Python Standard Library**: JSON, os, logging, datetime for core functionality
- **No Database Required**: Uses file system for data persistence, making deployment simpler

### Future Integration Points
- **Map Services**: Currently uses OpenStreetMap but architected to easily switch to Google Maps API
- **Email Services**: Structure in place for integration with SendGrid/Mailgun for user notifications
- **Authentication**: Session management prepared for future user account system
- **External APIs**: CORS-enabled backend ready for third-party movie/location data integration