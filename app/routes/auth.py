from flask import Blueprint, request, jsonify, make_response
from werkzeug.security import generate_password_hash, check_password_hash
import jwt

import uuid

from ..db.models.User import User
from ..db import db

from ..auth.authentication import (
    create_access_token,
    refresh_route,
    required_authentication,
)
from ..utils.format_utils import format_iter_in_text
from ..utils.jwt_utils import get_cookies_refresh, decode_jwt
from ..utils.datetime_utils import calculate_seconds_of_now_future_date
from ..env_variables import is_dev
from ..redis.redis_manager import Redis_Client


auth_bp = Blueprint("auth_bp", __name__, url_prefix="/users")

OBRIGATORY_FIELDS = ("user", "password")
OBRIGATORY_FIELDS_LOGIN = ("username", "password")


@auth_bp.route("", methods=["POST"])
def createNewUser():
    data = request.get_json()

    if len(set(OBRIGATORY_FIELDS).difference(data)):
        return jsonify(
            {
                "error": f"Campos insuficientes faltam {format_iter_in_text(set(OBRIGATORY_FIELDS).difference(set(data)))}"
            }
        ), 401

    if len(data["user"]) > 100 or len(data["password"]) > 100:
        return jsonify(
            {
                "error": "many characters",
                "details": f"O(s) campo(s) {format_iter_in_text([field for field, value in data.items() if field in OBRIGATORY_FIELDS and len(str(value)) > 100])} tem mais de 100 caracteres.",
                "manyCharacters": True,
            }
        ), 200

    hasRepeated = User.query.filter(User.user == data["user"]).first()

    if not hasRepeated is None:
        return jsonify(
            {"error": "Nomes de usuário repetidos", "hasRepeated": True}
        ), 200

    userId = uuid.uuid4().hex
    new_password = generate_password_hash(data["password"])
    acess_token, refresh_token = create_access_token(identify=userId)
    new_user = User(
        user=data["user"],  # type:ignore
        password=new_password,  # type:ignore
        id=userId,  # type:ignore
        cart=[],  # type:ignore
    )

    try:
        db.session.add(new_user)
        db.session.commit()
        response = make_response(
            jsonify(
                {
                    "user": data["user"],
                    "cart": [],
                }
            ),
            201,
        )
        response.set_cookie(
            key="acess_token",
            value=acess_token,
            max_age=3600,
            secure=True,
            httponly=True,
            samesite="None",
        )
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            max_age=3600 * 24 * 7,
            secure=True,
            httponly=True,
            samesite="None",
        )

        response.set_cookie(
            key="is_logged",
            value="true",
            max_age=3600 * 24 * 7,
            secure=True,
            httponly=False,
            samesite="None",
        )

        return response

    except Exception as e:
        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@auth_bp.route("/login", methods=["POST"])
def loginUser():
    try:
        data = request.get_json()

        if len(set(OBRIGATORY_FIELDS_LOGIN).difference(data)):
            return jsonify(
                {
                    "error": f"Campos insuficientes faltam {format_iter_in_text(set(OBRIGATORY_FIELDS).difference(set(data)))}"
                }
            ), 401

        username = data["username"]
        password = data["password"]

        if len(username) > 100 or len(password) > 100:
            return jsonify(
                {
                    "error": "many characters",
                    "details": f"O(s) campo(s) {format_iter_in_text([field for field, value in data.items() if field in OBRIGATORY_FIELDS_LOGIN and len(str(value)) > 100])} tem mais de 100 caracteres.",
                    "manyCharacters": True,
                }
            ), 200

        selectedUser = User.query.filter(username == User.user).first()
        if selectedUser is None or not check_password_hash(
            selectedUser.password, password
        ):
            return jsonify({"auth": False, "message": "Usuário não encontrado"}), 200

        acess_token, refresh_token = create_access_token(selectedUser.id)
        response = make_response(
            jsonify(
                {
                    "auth": True,
                    "user": selectedUser.user,
                    "cart": selectedUser.cart,
                }
            ),
            201,
        )
        response.set_cookie(
            key="acess_token",
            value=acess_token,
            max_age=3600,
            secure=True,
            httponly=True,
            samesite="None",
        )
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            max_age=3600 * 24 * 7,
            secure=True,
            httponly=True,
            samesite="None",
        )
        response.set_cookie(
            key="is_logged",
            value="true",
            max_age=3600 * 24 * 7,
            secure=True,
            httponly=False,
            samesite="None",
        )
        return response
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@auth_bp.route("/refresh", methods=["POST"])
@refresh_route
def refresh(identify):
    acess_token, refresh_token = create_access_token(identify=identify)

    response = make_response(jsonify({"status": "refreshed"}))

    response.set_cookie(
        key="acess_token",
        value=acess_token,
        max_age=3600,
        httponly=True,
        samesite="None",
        secure=True,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=3600 * 24 * 7,
        httponly=True,
        samesite="None",
        secure=not is_dev,
    )
    response.set_cookie(
        key="is_logged",
        value="true",
        max_age=3600 * 24 * 7,
        secure=True,
        httponly=False,
        samesite="None",
    )
    return response


@auth_bp.route("/logout", methods=["DELETE"])
@required_authentication
def logout(id):
    r = Redis_Client()
    tokens = get_cookies_refresh()
    if not tokens or not "acess_token" in tokens or not "refresh_token" in tokens:
        return jsonify(
            {
                "error": "É preciso de acess_token e refresh token",
                "type_error": "Insuficient",
            }
        ), 400
    try:
        acess_token_payload = decode_jwt(tokens["acess_token"], key_payload="")
        expire_time_acess_token = calculate_seconds_of_now_future_date(
            acess_token_payload["expiration_date"]
        )
        expire_time_refresh_token = calculate_seconds_of_now_future_date(
            decode_jwt(tokens["refresh_token"], "expiration_date")  # type:ignore
        )

        r.put_in_redis(
            tokens["acess_token"],
            time=int(expire_time_acess_token),
            id=acess_token_payload["identify"],
            acess_token=True,
        )
        r.put_in_redis(
            tokens["refresh_token"],
            time=int(expire_time_refresh_token),
            id=acess_token_payload["identify"],
            acess_token=False,
        )
        return jsonify({"status": "correct"}), 200
    except jwt.DecodeError:
        return jsonify(
            {
                "status": "error",
                "type_error": "invalid",
                "details": "Invalid token passed",
            }
        ), 400
    except Exception as err:
        return jsonify({"status": "error", "details": str(err)}), 500
