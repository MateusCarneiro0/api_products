from flask import Flask
from flask_cors import CORS

from .db import db

from .redis.redis_manager import Redis_Client

from .env_variables import treated_uri, client_site, redis_host, redis_port

from .routes.users import users_bp
from .routes.auth import auth_bp
from .routes.products import products_bp

from .middlewares.rls_middleware import add_token_in_context, reset_context

from typing import TypedDict


class ConfigType(TypedDict, total=False):
    test_redis_url: str
    test_postgres_url: str
    init_services: bool


def create_app(config: ConfigType | None = None) -> Flask:
    app = Flask(__name__)
    DATABASE_URI = (
        config.get("test_postgres_url", treated_uri) if config else treated_uri
    )
    REDIS_URI = config.get("test_redis_url", redis_host) if config else redis_host
    CORS(
        app,
        origins=["http://localhost:5173", client_site, "http://localhost:4173"],
        supports_credentials=True,
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True,
        "pool_recycle": 1800,
    }
    if config and config.get("init_services"):
        redis = Redis_Client(REDIS_URI, port=redis_port, db=0, decode_responses=True)

        redis.healthy()

    db.init_app(app=app)

    app.register_blueprint(users_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)

    app.before_request(add_token_in_context)
    app.teardown_request(reset_context)

    return app
