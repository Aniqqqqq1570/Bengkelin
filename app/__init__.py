from flask import Flask
from config import Config
from app.extensions import db, migrate, login_manager


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inisialisasi ekstensi
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Import model
    from app import models

    # Import routes
    from app.routes.auth import auth_bp

    # Registrasi Blueprint
    app.register_blueprint(auth_bp)

    return app