from ..db import current_token
from ..utils.jwt_utils import get_identify_token, decode_jwt
from flask import g, request
from sqlalchemy import event, Engine
import jwt

WITHOUT_AUTHENTICATION_ROUTES = (
    "products",
    "",
    "createnewuser",
    "login",
    "users",
    "users/login",
)


def add_token_in_context():
    requested_url = request.path

    if requested_url.split("/")[1] in WITHOUT_AUTHENTICATION_ROUTES:
        return
    try:
        cookie = decode_jwt(
            get_identify_token(is_acess_token=True), key_payload="identify"
        )

        if not cookie:
            return

        g.current_token = current_token.set(str(cookie))
    except jwt.DecodeError:
        print("Erro no token")
        return
    except jwt.ExpiredSignatureError:
        print("Erro na expiração")
        return


def reset_context(exception=None):
    requested_url = request.path

    if requested_url.split("/")[1] in WITHOUT_AUTHENTICATION_ROUTES:
        return
    reset_token = g.pop("current_token", None)

    if reset_token is not None:
        current_token.reset(reset_token)


@event.listens_for(Engine, "before_cursor_execute")
def receive_before_cursor_execute(
    session, cursor, context, statement, parameters, executemany
):
    current_user = current_token.get()
    if current_user is not None:
        cursor.execute("SET app.current_id = %s", (str(current_user),))
