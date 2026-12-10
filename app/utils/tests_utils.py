from flask.testing import FlaskClient
from werkzeug.test import TestResponse, Cookie
from .format_utils import format_iter_in_text
from ..types.token_types import Cookie_Payload


def get_cookie(cookie_name: str, response: TestResponse) -> str:
    cookies = response.headers.getlist("Set-Cookie")

    cookie = next(
        (
            cookie
            for cookie in cookies
            if cookie_name in cookie.split(";")[0].split("=")[0]
        )
    )

    return cookie


def create_user(
    client: FlaskClient,
    username: str = "TEST_USERNAME",
    password: str = "TEST_PASSWORD",
) -> TestResponse:
    response = client.post("/users", json={"user": username, "password": password})

    return response


def login_user(
    client: FlaskClient,
    username: str = "TEST_USERNAME",
    password: str = "TEST_PASSWORD",
) -> TestResponse:
    response = client.post(
        "/users/login", json={"username": username, "password": password}
    )

    return response


def convert_cookies_in_tokens(client: FlaskClient) -> Cookie_Payload:
    acess_token = client.get_cookie("acess_token")
    refresh_token = client.get_cookie("refresh_token")
    if not acess_token or not refresh_token:
        raise Exception(
            f"O(s) token(s) que falta(m) é(são): {format_iter_in_text(set([acess_token, refresh_token]).difference([tk for tk in (acess_token, refresh_token) if tk]))}"
        )
    return {"acess_token": acess_token, "refresh_token": refresh_token}


def set_cookies_in_client(client: FlaskClient) -> Cookie_Payload:
    tokens = convert_cookies_in_tokens(client=client)

    client.set_cookie("acess_token", tokens["acess_token"].value)
    client.set_cookie("refresh_token", tokens["refresh_token"].value)

    return tokens
