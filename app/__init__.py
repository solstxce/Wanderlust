from flask import Flask
from dotenv import load_dotenv
import os

load_dotenv()

def create_app():
    app = Flask(__name__, 
                template_folder='../templates',
                static_folder='../static')
    
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['GOOGLE_MAPS_API_KEY'] = os.getenv('GOOGLE_MAPS_API_KEY', '')
    app.config['EVENTBRITE_API_KEY'] = os.getenv('EVENTBRITE_API_KEY', '')
    app.config['GEMINI_API_KEY'] = os.getenv('GEMINI_API_KEY', '')
    
    from app.routes import main_bp
    app.register_blueprint(main_bp)
    
    return app
