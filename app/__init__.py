"""Flask API Starter — App factory and configuration."""

import os

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_pymongo import PyMongo
from flasgger import Swagger

load_dotenv()

mongo = PyMongo()
jwt = JWTManager()


def create_app():
    app = Flask(__name__)

    # Config
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret")
    app.config["MONGO_URI"] = os.getenv("MONGO_URI", "mongodb://localhost:27017/flask_api")
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600  # 1 hour
    app.config["SWAGGER"] = {
        "title": "Flask API Starter",
        "description": "A production-ready REST API boilerplate with JWT auth and MongoDB.",
        "version": "1.0.0",
        "termsOfService": "",
        "contact": {"name": "aymandev", "url": "https://github.com/aymandev-1"},
    }

    # Extensions
    CORS(app)
    mongo.init_app(app)
    jwt.init_app(app)
    Swagger(app)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.users import users_bp
    from app.routes.items import items_bp
    from app.routes.health import health_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(users_bp, url_prefix="/api/users")
    app.register_blueprint(items_bp, url_prefix="/api/items")
    app.register_blueprint(health_bp, url_prefix="/api")

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return {"error": "Not found", "message": "The requested resource does not exist."}, 404

    @app.errorhandler(500)
    def server_error(e):
        return {"error": "Internal server error", "message": "Something went wrong."}, 500

    @app.errorhandler(429)
    def rate_limit(e):
        return {"error": "Too many requests", "message": "Rate limit exceeded. Try again later."}, 429

    return app
