import jwt
from flask import request
from ..env_variables import secret_key_jwt, algorithm
from ..types.token_types import Acess_Token, Refresh_Token
from werkzeug.exceptions import abort 
from typing import overload, TypeVar, Literal, Any

T = TypeVar("T")
class NotFoundTokenError(Exception):
    def __init__(self, message):
        self.message = message


class InvalidToken(Exception):
    def __init__(self, message):
        self.message = message


def get_identify_token(is_acess_token=True):
    cookies_token = request.cookies.get(
        f"{'acess_token' if is_acess_token else 'refresh_token'}"
    )
    if cookies_token:
        return cookies_token
    authorization = request.headers.get("Authorization")
    if not authorization:
        raise NotFoundTokenError("Not found a token")
    token = authorization.split(" ")[1].strip()
    return token

@overload
def decode_jwt(token: str ,key_payload: Literal[""]) -> dict[str, Acess_Token | Refresh_Token]: ...

@overload
def decode_jwt(token: str, key_payload: str) -> str: ...

def decode_jwt(token, key_payload="") -> dict[str, Acess_Token | Refresh_Token] | str | None:
    payload = jwt.decode(jwt=token, key=secret_key_jwt, algorithms=[algorithm])

    return payload[key_payload] if key_payload else payload


def get_cookies_refresh():
    acess_token_cookie = request.cookies.get("acess_token")
    refresh_token_cookie = request.cookies.get("refresh_token")
    if not acess_token_cookie or not refresh_token_cookie:
        tokens = request.get_json()
        if not tokens or "acess_token" not in tokens or "refresh_token" not in tokens:
            abort(400,description=f"É necessário acess token e refresh token nos cookies ou no body")
        return tokens
    return {"acess_token": acess_token_cookie, "refresh_token": refresh_token_cookie}
