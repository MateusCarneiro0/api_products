from typing import TypedDict
from werkzeug.test import Cookie


class Acess_Token(TypedDict):
    identify: str
    exp: int
    iat: int
    type: str
    session_id: str
    expiration_date: str


class Refresh_Token(TypedDict):
    sub: str
    type: str
    iat: int
    exp: int
    session_id: str
    expiration_date: str


class Cookie_Payload(TypedDict):
    acess_token: Cookie
    refresh_token: Cookie
