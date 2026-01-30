from flask import Blueprint, render_template, request, jsonify, current_app
from app.services.google_maps import GoogleMapsService
from app.services.eventbrite import EventbriteService
from app.services.gemini import GeminiService

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html', 
                         google_maps_key=current_app.config['GOOGLE_MAPS_API_KEY'])

@main_bp.route('/generate-itinerary', methods=['POST'])
def generate_itinerary():
    data = request.json
    destination = data.get('destination', '')
    start_date = data.get('start_date', '')
    end_date = data.get('end_date', '')
    interests = data.get('interests', [])
    budget_range = data.get('budget_range', '')
    budget_custom = data.get('budget_custom')
    
    if not destination or not start_date or not end_date:
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        # Initialize services
        maps_service = GoogleMapsService(current_app.config['GOOGLE_MAPS_API_KEY'])
        events_service = EventbriteService(current_app.config['EVENTBRITE_API_KEY'])
        gemini_service = GeminiService(current_app.config['GEMINI_API_KEY'])
        
        # Fetch tourist attractions
        attractions = maps_service.get_tourist_attractions(destination)
        
        # Fetch restaurants
        restaurants = maps_service.get_restaurants(destination)
        
        # Fetch events
        events = events_service.get_events(destination, start_date, end_date)
        
        # Generate itinerary using Gemini
        itinerary = gemini_service.generate_itinerary(
            destination=destination,
            start_date=start_date,
            end_date=end_date,
            interests=interests,
            attractions=attractions,
            restaurants=restaurants,
            events=events,
            budget_range=budget_range,
            budget_custom=budget_custom
        )
        
        return jsonify({
            'success': True,
            'itinerary': itinerary,
            'attractions': attractions[:10],
            'restaurants': restaurants[:10],
            'events': events[:10]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/search-places', methods=['POST'])
def search_places():
    data = request.json
    query = data.get('query', '')
    location = data.get('location', '')
    
    if not query:
        return jsonify({'error': 'Query is required'}), 400
    
    try:
        maps_service = GoogleMapsService(current_app.config['GOOGLE_MAPS_API_KEY'])
        places = maps_service.search_places(query, location)
        return jsonify({'success': True, 'places': places})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/get-events', methods=['POST'])
def get_events():
    data = request.json
    location = data.get('location', '')
    start_date = data.get('start_date', '')
    end_date = data.get('end_date', '')
    
    try:
        events_service = EventbriteService(current_app.config['EVENTBRITE_API_KEY'])
        events = events_service.get_events(location, start_date, end_date)
        return jsonify({'success': True, 'events': events})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
