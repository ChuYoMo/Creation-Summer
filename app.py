from datetime import date

from flask import Flask, url_for
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from config import Config, SQLITE_DATABASE_URI
from models import db
from routes.admin import admin_bp
from routes.auth import auth_bp
from routes.user import user_bp
from utils.auth import user_session_url_args
from utils.seed import maintain_runtime_data, seed_data


def resolve_database_uri():
    database_uri = Config.SQLALCHEMY_DATABASE_URI
    if not database_uri.startswith("mysql"):
        return database_uri

    try:
        engine = create_engine(database_uri, pool_pre_ping=True)
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        engine.dispose()
        return database_uri
    except SQLAlchemyError as exc:
        print(f"MySQL 配置不可用，已切换到 SQLite 本地演示：{exc}")
        return SQLITE_DATABASE_URI


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["SQLALCHEMY_DATABASE_URI"] = resolve_database_uri()
    app.config["LAST_DATA_MAINTENANCE_DATE"] = None
    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)

    @app.before_request
    def refresh_runtime_data():
        today = date.today()
        if app.config.get("LAST_DATA_MAINTENANCE_DATE") != today:
            maintain_runtime_data()
            app.config["LAST_DATA_MAINTENANCE_DATE"] = today

    @app.context_processor
    def inject_session_helpers():
        def user_url_for(endpoint, **values):
            values.update(user_session_url_args())
            return url_for(endpoint, **values)

        return {"user_session_args": user_session_url_args, "user_url_for": user_url_for}

    with app.app_context():
        db.create_all()
        seed_data()
        app.config["LAST_DATA_MAINTENANCE_DATE"] = date.today()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
