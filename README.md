# 🌍 Wanderlust - Tourist Itinerary Planner

AI-powered travel itinerary generator that creates custom day-wise plans using live tourist, restaurant, and events data.

![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Python](https://img.shields.io/badge/Python-3.11+-blue)

## ✨ Features

- **AI-Powered Planning**: Gemini AI creates personalized itineraries based on your interests
- **Live Data Integration**: Real-time attractions and restaurants from Google Maps
- **Event Discovery**: Find local events via Eventbrite API
- **Day-by-Day Schedules**: Optimized timing with travel tips
- **Budget Estimates**: Get cost breakdowns for your trip
- **Beautiful UI**: Warm sunset & ocean-themed design with Nunito + Playfair Display fonts

## 🚀 Quick Start

### 1. Clone and Install

```bash
cd TouristItineraryPlanner
pip install -e .
```

### 2. Set Up API Keys

Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
```

Get your API keys from:
- **Google Maps**: [Google Cloud Console](https://console.cloud.google.com/apis/credentials) (enable Places, Geocoding, Maps JavaScript APIs)
- **Eventbrite**: [Eventbrite API](https://www.eventbrite.com/platform/api-keys)
- **Gemini**: [Google AI Studio](https://makersuite.google.com/app/apikey)

### 3. Run the App

```bash
python main.py
```

Visit `http://localhost:5000` in your browser.

## 📁 Project Structure

```
TouristItineraryPlanner/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── routes.py             # API endpoints
│   └── services/
│       ├── google_maps.py    # Google Maps API integration
│       ├── eventbrite.py     # Eventbrite API integration
│       └── gemini.py         # Gemini AI itinerary generation
├── templates/
│   └── index.html            # Main HTML template
├── static/
│   ├── css/style.css         # Sunset/Ocean themed styles
│   └── js/app.js             # Frontend JavaScript
├── main.py                   # Application entry point
├── .env.example              # Environment variables template
└── pyproject.toml            # Python dependencies
```

## 🎨 Design

**Color Palette:**
- Primary: Warm Coral `#E07A5F` (sunset vibes)
- Secondary: Ocean Teal `#3D5A80` (travel/adventure)
- Accent: Golden Sand `#F4A261`

**Typography:**
- Headings: Playfair Display (elegant, travel-magazine feel)
- Body: Nunito (friendly, readable)

## 📝 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main page |
| `/generate-itinerary` | POST | Generate AI itinerary |
| `/search-places` | POST | Search for places |
| `/get-events` | POST | Fetch events |

## 🛠️ Built With

- **Flask** - Web framework
- **Google Maps API** - Places, Geocoding
- **Eventbrite API** - Event discovery
- **Gemini AI** - Itinerary generation
- **HTML/CSS/JS** - Frontend

---

Made with ❤️ for travelers | Feb–May 2024