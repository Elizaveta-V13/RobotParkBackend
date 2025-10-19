from flask import Flask, jsonify
from sqlalchemy.engine import Engine
from sqlalchemy import event
from flask_migrate import Migrate
from config import Config
from models import db
from routes.mission_types import mission_types_bp
from routes.missions import missions_bp
from routes.robots import robots_bp
from routes.reports import reports_bp
from flask_cors import CORS


def create_app(conf=Config):
    app = Flask(__name__)
    CORS(app)
    app.config.from_object(conf)

    # Инициализация базы данных
    db.init_app(app)

    # Инициализация миграций
    migrate = Migrate(app, db)

    # Регистрация blueprintов
    app.register_blueprint(mission_types_bp, url_prefix='/mission_types')
    app.register_blueprint(missions_bp, url_prefix='/missions')
    app.register_blueprint(robots_bp, url_prefix='/robots')
    app.register_blueprint(reports_bp, url_prefix='/reports')

    # CLI команды для миграций
    @app.cli.command('db-init')
    def db_init():
        """Инициализация миграций"""
        import os
        if not os.path.exists('migrations'):
            os.system('flask db init')
            print("Миграции инициализированы")

    # Включение ограничений на внешние ключи для sqlite
    @event.listens_for(Engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    # Обработчики ошибок
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

    # Создание таблиц при первом запуске
    with app.app_context():
        db.create_all()

    migrate = Migrate(app, db, render_as_batch=True)

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
