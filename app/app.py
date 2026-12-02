from flask import Flask, jsonify
from flask_cors import CORS

from sqlalchemy import select

from .db import db
from .db.models.Product import Product

from .redis.redis_manager import Redis_Client 

from .env_variables import treated_uri, client_site, host, port, is_dev,redis_host,redis_port

from .routes.users import users_bp
from .routes.auth import auth_bp
from .routes.products import products_bp

from .middlewares.rls_middleware import add_token_in_context, reset_context



def create_app() -> Flask:
    app = Flask(__name__)

    CORS(
        app,
        origins=["http://localhost:5173", client_site, "http://localhost:4173"],
        supports_credentials=True,
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = treated_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True,
        "pool_recycle": 1800,
    }

    redis = Redis_Client(redis_host,port=redis_port,db=0,decode_responses=True)

    redis.healthy()

    db.init_app(app=app)

    app.register_blueprint(users_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)

    app.before_request(add_token_in_context)
    app.teardown_request(reset_context)

    @app.route("/")
    def fetchProducts():
        selected_products = select(Product).limit(50)
        raw_products = db.session.scalars(selected_products).all()
        products = [product.to_dict() for product in raw_products]
        return jsonify(products)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=host, port=port, debug=is_dev)
