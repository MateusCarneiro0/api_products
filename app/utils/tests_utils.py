from flask.testing import FlaskClient
from werkzeug.test import TestResponse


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
