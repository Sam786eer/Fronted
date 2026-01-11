"""
Flask application factory.
Creates and configures the Flask app instance.
"""
from flask import Flask
import os


def create_app(config_name: str = "development") -> Flask:
    """
    Application factory function.
    
    Args:
        config_name: Configuration environment (development/production)
        
    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__)
    
    # Configuration
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max file size
    app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "..", "uploads")
    
    # Ensure upload folder exists
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    
    # Register blueprints
    from app.routes.ui_routes import ui_bp
    from app.routes.api_routes import api_bp
    
    app.register_blueprint(ui_bp)
    app.register_blueprint(api_bp)
    
    return app
