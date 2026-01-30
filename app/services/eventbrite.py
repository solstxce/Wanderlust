import requests
from datetime import datetime
from typing import Optional


class EventbriteService:
    BASE_URL = "https://www.eventbriteapi.com/v3"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
    
    def get_events(self, location: str, start_date: str, end_date: str, 
                   categories: Optional[list] = None) -> list:
        """
        Fetch events in a location within a date range.
        
        Args:
            location: City or address to search
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            categories: Optional list of category IDs to filter
        """
        url = f"{self.BASE_URL}/events/search/"
        
        # Convert dates to ISO format
        start_datetime = f"{start_date}T00:00:00Z"
        end_datetime = f"{end_date}T23:59:59Z"
        
        params = {
            'location.address': location,
            'location.within': '25km',
            'start_date.range_start': start_datetime,
            'start_date.range_end': end_datetime,
            'expand': 'venue,category,format',
            'sort_by': 'date'
        }
        
        if categories:
            params['categories'] = ','.join(categories)
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            data = response.json()
            
            if 'events' not in data:
                return []
            
            events = []
            for event in data.get('events', []):
                events.append(self._parse_event(event))
            
            return events
            
        except Exception as e:
            print(f"Eventbrite API error: {e}")
            return []
    
    def get_event_details(self, event_id: str) -> dict:
        """Get detailed information about a specific event."""
        url = f"{self.BASE_URL}/events/{event_id}/"
        params = {
            'expand': 'venue,category,format,ticket_classes'
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            data = response.json()
            return self._parse_event(data)
        except Exception as e:
            print(f"Eventbrite API error: {e}")
            return {}
    
    def get_categories(self) -> list:
        """Fetch available event categories."""
        url = f"{self.BASE_URL}/categories/"
        
        try:
            response = requests.get(url, headers=self.headers)
            data = response.json()
            
            categories = []
            for cat in data.get('categories', []):
                categories.append({
                    'id': cat.get('id'),
                    'name': cat.get('name'),
                    'short_name': cat.get('short_name')
                })
            
            return categories
        except Exception as e:
            print(f"Eventbrite API error: {e}")
            return []
    
    def _parse_event(self, event: dict) -> dict:
        """Parse event data into a consistent format."""
        venue = event.get('venue', {})
        
        # Parse start time
        start_info = event.get('start', {})
        start_time = start_info.get('local', '')
        
        # Parse end time
        end_info = event.get('end', {})
        end_time = end_info.get('local', '')
        
        # Get logo/image
        logo = event.get('logo', {})
        image_url = logo.get('url', '') if logo else ''
        
        return {
            'id': event.get('id'),
            'name': event.get('name', {}).get('text', ''),
            'description': event.get('description', {}).get('text', '')[:500] if event.get('description') else '',
            'url': event.get('url'),
            'start_time': start_time,
            'end_time': end_time,
            'is_free': event.get('is_free', False),
            'venue': {
                'name': venue.get('name', ''),
                'address': venue.get('address', {}).get('localized_address_display', ''),
                'latitude': venue.get('latitude'),
                'longitude': venue.get('longitude')
            } if venue else None,
            'category': event.get('category', {}).get('name', '') if event.get('category') else '',
            'format': event.get('format', {}).get('name', '') if event.get('format') else '',
            'image_url': image_url,
            'online_event': event.get('online_event', False)
        }
