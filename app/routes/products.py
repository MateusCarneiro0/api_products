from flask import Blueprint, jsonify,request
from sqlalchemy import select
from ..db.models.Product import Product
from ..db.SearcherProducts import SearcherProducts
from ..db import db

products_bp = Blueprint("products_bp", __name__, url_prefix="/products")


@products_bp.route("/<string:id>")
def fetchProductsId(id):
    
    product = Product.query.get_or_404(id)
    if not product == None:
        return jsonify(product.to_dict()), 200
    else:
        return jsonify({"error": "product not found"}), 404


@products_bp.route("/")
def fetchProducts():
    products_limit = int(request.args.get("limit") or 50)

    if not request.args.get("q"):
        selected_products = select(Product).limit(products_limit)
        raw_products = db.session.scalars(selected_products).all()
        products = [product.to_dict() for product in raw_products]
        return jsonify(products)
    else:
        searcher = SearcherProducts(request.args["q"])
        raw_data = searcher(with_rank=False,limit = products_limit).scalars().all()
        data = [product.to_dict() for product in raw_data]
        return jsonify(data)
