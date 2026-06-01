from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'my_fitness_secret_key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
        'DATABASE_URL',
        'postgresql://fitness_user:fitness_pass@db:5432/fitness_db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Пожалуйста, войдите в систему'

    from app.routes.auth import auth_bp
    from app.routes.clients import clients_bp
    from app.routes.subscriptions import subscriptions_bp
    from app.routes.schedule import schedule_bp
    from app.routes.main import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(clients_bp)
    app.register_blueprint(subscriptions_bp)
    app.register_blueprint(schedule_bp)
    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()
        _migrate_db()

    return app

def _migrate_db():
    """добавляет новые колонки в существующие таблицы если их нет"""
    try:
        db.session.execute(db.text(
            "ALTER TABLE trainers ADD COLUMN IF NOT EXISTS photo VARCHAR(200)"
        ))
        db.session.commit()
    except Exception:
        db.session.rollback()
