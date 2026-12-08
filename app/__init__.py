"""SkillZen AI - Application Factory"""
import os
from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, text

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()


def _ensure_schema_columns():
    """Add any newly introduced columns on pre-existing SQLite/SQL tables."""
    inspector = inspect(db.engine)
    if 'student_profiles_extended' in inspector.get_table_names():
        columns = {col['name'] for col in inspector.get_columns('student_profiles_extended')}
        if 'password_hash' not in columns:
            db.session.execute(
                text('ALTER TABLE student_profiles_extended ADD COLUMN password_hash VARCHAR(255)')
            )
            db.session.commit()


def create_app(config_overrides=None):
    app = Flask(__name__, template_folder='../templates', static_folder='../static')

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-12345')
    database_url = os.getenv('DATABASE_URL', 'sqlite:///skillzen.db')
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max upload size
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

    if config_overrides:
        app.config.update(config_overrides)

    db.init_app(app)
    login_manager.init_app(app)
    CORS(app, supports_credentials=True)

    from app.routes import (
        main_bp,
        auth_bp,
        student_bp,
        admin_bp,
        api_bp,
        profile_bp,
        analytics_bp,
    )

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(profile_bp, url_prefix='/profile')
    app.register_blueprint(analytics_bp, url_prefix='/analytics')

    with app.app_context():
        db.create_all()
        _ensure_schema_columns()

        # Optional first-run admin setup for hosted environments. Keep the
        # password in the host's secret environment variables, never in Git.
        admin_username = os.getenv('ADMIN_USERNAME')
        admin_password = os.getenv('ADMIN_PASSWORD')
        if admin_username and admin_password:
            from app.models import Admin
            admin = Admin.query.filter_by(username=admin_username).first()
            if admin is None:
                admin = Admin(username=admin_username)
                db.session.add(admin)
            admin.set_password(admin_password)
            db.session.commit()

    return app


@login_manager.user_loader
def load_user(user_id):
    from app.models import Admin
    return db.session.get(Admin, int(user_id))
