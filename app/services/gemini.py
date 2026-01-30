import google.generativeai as genai
from datetime import datetime, timedelta
import json


class GeminiService:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    def generate_itinerary(self, destination: str, start_date: str, end_date: str,
                          interests: list, attractions: list, restaurants: list,
                          events: list, budget_range: str = None, budget_custom: float = None) -> dict:
        """
        Generate a day-wise itinerary using Gemini AI.
        
        Args:
            destination: The travel destination
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            interests: List of user interests (e.g., ['culture', 'food', 'adventure'])
            attractions: List of tourist attractions from Google Maps
            restaurants: List of restaurants from Google Maps
            events: List of events from Eventbrite
            budget_range: Budget range (budget, moderate, comfortable, luxury)
            budget_custom: Custom daily budget in INR
        """
        # Calculate number of days
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        num_days = (end - start).days + 1
        
        # Determine budget constraints
        budget_text = self._format_budget(budget_range, budget_custom, num_days)
        
        # Prepare context for Gemini
        attractions_text = self._format_places(attractions[:15], "attractions")
        restaurants_text = self._format_places(restaurants[:15], "restaurants")
        events_text = self._format_events(events[:10])
        
        prompt = f"""You are an expert travel planner. Create a detailed {num_days}-day itinerary for a trip to {destination} from {start_date} to {end_date}.

User Interests: {', '.join(interests) if interests else 'General sightseeing, local food, and cultural experiences'}

{budget_text}

Available Tourist Attractions:
{attractions_text}

Available Restaurants:
{restaurants_text}

Upcoming Events:
{events_text}

Please create a comprehensive day-by-day itinerary in JSON format that STAYS WITHIN THE BUDGET CONSTRAINT. For each day, include:
- Morning, afternoon, and evening activities
- Recommended places to visit (use the actual places from the lists above when possible)
- Restaurant recommendations for meals
- Any relevant events happening on that day
- Approximate timing for each activity
- Brief tips or notes

Return ONLY valid JSON in this exact format:
{{
    "destination": "{destination}",
    "trip_summary": "Brief overview of the trip",
    "days": [
        {{
            "day_number": 1,
            "date": "YYYY-MM-DD",
            "theme": "Day's theme (e.g., 'Historical Exploration')",
            "activities": [
                {{
                    "time": "09:00 AM",
                    "type": "attraction|restaurant|event|transport",
                    "name": "Place name",
                    "description": "What to do/expect",
                    "duration": "2 hours",
                    "tips": "Any helpful tips"
                }}
            ]
        }}
    ],
    "general_tips": ["List of general travel tips for the destination"],
    "estimated_budget": {{
        "currency": "INR",
        "low": 0,
        "high": 0,
        "breakdown": {{
            "accommodation": "estimate",
            "food": "estimate",
            "activities": "estimate",
            "transport": "estimate"
        }}
    }}
}}
"""
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text
            
            # Clean up the response - remove markdown code blocks if present
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0]
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0]
            
            itinerary = json.loads(response_text.strip())
            return itinerary
            
        except json.JSONDecodeError as e:
            # If JSON parsing fails, return a structured error
            return {
                "error": "Failed to parse itinerary",
                "raw_response": response_text if 'response_text' in locals() else str(e),
                "destination": destination,
                "days": []
            }
        except Exception as e:
            return {
                "error": str(e),
                "destination": destination,
                "days": []
            }
    
    def enhance_activity(self, activity_name: str, destination: str) -> dict:
        """Get more details about a specific activity or place."""
        prompt = f"""Provide detailed information about "{activity_name}" in {destination}.
        
Return JSON with:
{{
    "name": "{activity_name}",
    "description": "Detailed description",
    "best_time_to_visit": "Recommended timing",
    "duration": "How long to spend",
    "highlights": ["List of must-see things"],
    "tips": ["Practical tips"],
    "nearby_food": ["Nearby restaurant recommendations"],
    "accessibility": "Accessibility information"
}}
"""
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text
            
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0]
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0]
            
            return json.loads(response_text.strip())
        except Exception as e:
            return {"error": str(e)}
    
    def _format_places(self, places: list, place_type: str) -> str:
        """Format places list for the prompt."""
        if not places:
            return f"No {place_type} data available."
        
        formatted = []
        for i, place in enumerate(places, 1):
            rating = place.get('rating', 'N/A')
            price = '💰' * place.get('price_level', 0) if place.get('price_level') else ''
            formatted.append(f"{i}. {place['name']} - Rating: {rating}/5 {price}")
            if place.get('address'):
                formatted.append(f"   Address: {place['address']}")
        
        return '\n'.join(formatted)
    
    def _format_events(self, events: list) -> str:
        """Format events list for the prompt."""
        if not events:
            return "No events data available."
        
        formatted = []
        for i, event in enumerate(events, 1):
            formatted.append(f"{i}. {event['name']}")
            if event.get('start_time'):
                formatted.append(f"   Date: {event['start_time']}")
            if event.get('venue') and event['venue'].get('name'):
                formatted.append(f"   Venue: {event['venue']['name']}")
            if event.get('is_free'):
                formatted.append("   Free Event!")
        
        return '\n'.join(formatted)
    
    def _format_budget(self, budget_range: str, budget_custom: float, num_days: int) -> str:
        """Format budget constraints for the prompt."""
        if budget_custom:
            total_budget = budget_custom * num_days
            return f"""Budget Constraint: ₹{budget_custom:.0f} per day (Total: ₹{total_budget:.0f} for {num_days} days)
IMPORTANT: Select attractions, restaurants, and activities that fit within this daily budget. Prioritize free or low-cost options when possible."""
        
        budget_ranges = {
            'budget': (4000, 8000),
            'moderate': (8000, 16000),
            'comfortable': (16000, 28000),
            'luxury': (28000, 50000)
        }
        
        if budget_range in budget_ranges:
            low, high = budget_ranges[budget_range]
            total_low = low * num_days
            total_high = high * num_days
            return f"""Budget Constraint: ₹{low:,}-₹{high:,} per day ({budget_range.title()} tier) 
Total Trip Budget: ₹{total_low:,}-₹{total_high:,} for {num_days} days
IMPORTANT: Select attractions, restaurants, and activities appropriate for a {budget_range} budget. Include a mix of paid and free activities."""
        
        return "Budget: Flexible - include a variety of options from budget-friendly to premium experiences."
