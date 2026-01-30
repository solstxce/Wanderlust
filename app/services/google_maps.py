import requests
from typing import Optional


class GoogleMapsService:
    BASE_URL = "https://maps.googleapis.com/maps/api"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def get_tourist_attractions(self, location: str, radius: int = 10000) -> list:
        """Fetch tourist attractions near a location."""
        # First, geocode the location
        geocode_result = self._geocode(location)
        if not geocode_result:
            return []
        
        lat, lng = geocode_result['lat'], geocode_result['lng']
        
        # Search for tourist attractions
        url = f"{self.BASE_URL}/place/nearbysearch/json"
        params = {
            'location': f"{lat},{lng}",
            'radius': radius,
            'type': 'tourist_attraction',
            'key': self.api_key
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if data.get('status') != 'OK':
            return []
        
        attractions = []
        for place in data.get('results', []):
            attractions.append({
                'name': place.get('name'),
                'address': place.get('vicinity'),
                'rating': place.get('rating', 0),
                'total_ratings': place.get('user_ratings_total', 0),
                'place_id': place.get('place_id'),
                'location': place.get('geometry', {}).get('location'),
                'types': place.get('types', []),
                'photo_reference': self._get_photo_reference(place)
            })
        
        return attractions
    
    def get_restaurants(self, location: str, radius: int = 5000) -> list:
        """Fetch restaurants near a location."""
        geocode_result = self._geocode(location)
        if not geocode_result:
            return []
        
        lat, lng = geocode_result['lat'], geocode_result['lng']
        
        url = f"{self.BASE_URL}/place/nearbysearch/json"
        params = {
            'location': f"{lat},{lng}",
            'radius': radius,
            'type': 'restaurant',
            'key': self.api_key
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if data.get('status') != 'OK':
            return []
        
        restaurants = []
        for place in data.get('results', []):
            restaurants.append({
                'name': place.get('name'),
                'address': place.get('vicinity'),
                'rating': place.get('rating', 0),
                'total_ratings': place.get('user_ratings_total', 0),
                'price_level': place.get('price_level', 0),
                'place_id': place.get('place_id'),
                'location': place.get('geometry', {}).get('location'),
                'types': place.get('types', []),
                'photo_reference': self._get_photo_reference(place)
            })
        
        return restaurants
    
    def search_places(self, query: str, location: Optional[str] = None) -> list:
        """Search for places by text query."""
        url = f"{self.BASE_URL}/place/textsearch/json"
        params = {
            'query': query,
            'key': self.api_key
        }
        
        if location:
            geocode_result = self._geocode(location)
            if geocode_result:
                params['location'] = f"{geocode_result['lat']},{geocode_result['lng']}"
                params['radius'] = 10000
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if data.get('status') != 'OK':
            return []
        
        places = []
        for place in data.get('results', []):
            places.append({
                'name': place.get('name'),
                'address': place.get('formatted_address'),
                'rating': place.get('rating', 0),
                'place_id': place.get('place_id'),
                'location': place.get('geometry', {}).get('location'),
                'types': place.get('types', []),
                'photo_reference': self._get_photo_reference(place)
            })
        
        return places
    
    def get_place_details(self, place_id: str) -> dict:
        """Get detailed information about a place."""
        url = f"{self.BASE_URL}/place/details/json"
        params = {
            'place_id': place_id,
            'fields': 'name,formatted_address,formatted_phone_number,opening_hours,website,rating,reviews,photos,geometry',
            'key': self.api_key
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if data.get('status') != 'OK':
            return {}
        
        return data.get('result', {})
    
    def get_photo_url(self, photo_reference: str, max_width: int = 400) -> str:
        """Generate a photo URL from a photo reference."""
        return f"{self.BASE_URL}/place/photo?maxwidth={max_width}&photo_reference={photo_reference}&key={self.api_key}"
    
    def _geocode(self, address: str) -> Optional[dict]:
        """Convert address to coordinates."""
        url = f"{self.BASE_URL}/geocode/json"
        params = {
            'address': address,
            'key': self.api_key
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if data.get('status') != 'OK' or not data.get('results'):
            return None
        
        location = data['results'][0]['geometry']['location']
        return {'lat': location['lat'], 'lng': location['lng']}
    
    def _get_photo_reference(self, place: dict) -> Optional[str]:
        """Extract photo reference from place data."""
        photos = place.get('photos', [])
        if photos:
            return photos[0].get('photo_reference')
        return None
