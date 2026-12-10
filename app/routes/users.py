from flask import Blueprint, request, jsonify

from ..db.models.User import User
from ..db.models.Product import Product
from ..db import db

from ..auth.authentication import required_authentication

users_bp = Blueprint("users_bp", __name__, url_prefix="/users")


@users_bp.route("/me", methods=["GET"])
@required_authentication
def fetchUser(id):
    try:
        selectedUser = db.get_or_404(User,ident=id)
        if selectedUser is None:
            return jsonify({"error": "Not user found"}), 404
        return jsonify(
            {
                "user": selectedUser.user,
                "cart": selectedUser.cart,
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@users_bp.route("/cart", methods=["GET", "POST", "DELETE"])  # type: ignore
@required_authentication
def fetchCart(id):
    selectedUser = db.get_or_404(User,id)
    if request.method == "GET":
        try:
            cart = selectedUser.cart
            return jsonify({"cart": cart}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400
    elif request.method == "POST":
        try:
            product = request.get_json()["product"]
            if not product or "id" not in product:
                return jsonify({"error": "has not the parameter 'id'"}),400

            product_in_table = db.session.get(Product, product["id"])

            if product_in_table and product_in_table.compare_dicts(product=product):
                cart = list(selectedUser.cart) if selectedUser.cart is not None else []

                cart = [x for x in cart if x["id"] != product["id"]]

                cart.append(product)

                selectedUser.cart = cart

                db.session.commit()
            else:
                return jsonify(
                    {
                        "error": "Erro em adicionar o produto por campos insuficientes ou em excesso ou em contradição"
                    }
                ), 400
            return jsonify({"cart": selectedUser.cart}), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": str(e)}), 500
    elif request.method == "DELETE":
        try:
            product_id = request.get_json()["id"]
            cart = list(selectedUser.cart) if selectedUser.cart is not None else []
            new_cart = (
                list(filter(lambda product: product["id"] != product_id, cart))
                if selectedUser.cart is not None
                else []
            )
            if cart == new_cart:
                return jsonify({"error": "invalid id","type_error":"invalid"}), 400
            selectedUser.cart = new_cart

            db.session.commit()
            return jsonify({"cart": selectedUser.cart}), 200
        except Exception as e:
            db.session.rollback()
            return {"error": str(e)}, 500


@users_bp.route("/clearCart", methods=["DELETE"])
@required_authentication
def clearCart(id):
    try:
        selectedUser = User.query.get_or_404(id)
        selectedUser.cart = []
        db.session.commit()
        return jsonify({"cart": selectedUser.cart, "status": "clean"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


