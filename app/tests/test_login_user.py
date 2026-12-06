from flask.testing import FlaskClient
from ..utils.tests_utils import create_user


def test_login_user_happy(client: FlaskClient):
    """Testando o caminho feliz do login"""

    TEST_USERNAME = "TEST_USERNAME"

    create_user(client=client, username=TEST_USERNAME)

    response = client.post(
        "/users/login", json={"username": "TEST_USERNAME", "password": "TEST_PASSWORD"}
    )

    assert response.status_code == 201

    data = response.json

    assert data["auth"] == True  # type: ignore
    assert data["user"] == "TEST_USERNAME"  # type: ignore
    assert not data["cart"]  # type: ignore

    acess_token = client.get_cookie("acess_token")
    refresh_token = client.get_cookie("refresh_token")

    assert acess_token and refresh_token

    assert (
        acess_token.http_only
        and acess_token.secure
        and acess_token.same_site == "None"
        and acess_token.max_age == 3600
    )
    assert (
        refresh_token.http_only
        and acess_token.secure
        and acess_token.same_site == "None"
        and refresh_token.max_age == 3600 * 24 * 7
    )


def test_wrong_credentials(client: FlaskClient):
    """Testando quando o usuário digita credenciais erradas"""
    TEST_USERNAME_LOGIN = "TEST_USERNAME_LOGIN"

    create_user(client=client, username=TEST_USERNAME_LOGIN)

    # Usuário errado

    response_wrong_user = client.post(
        "/users/login", json={"username": "ERROR", "password": "TEST_PASSWORD"}
    )

    assert not response_wrong_user.json["auth"]  # type: ignore

    # Senha errada

    response_wrong_password = client.post(
        "/users/login", json={"username": TEST_USERNAME_LOGIN, "password": "ERROR"}
    )

    assert not response_wrong_password.json["auth"]  # type: ignore

    # Os 2 errados

    response_wrong_all = client.post(
        "/users/login", json={"username": "ERROR", "password": "ERROR"}
    )
    assert not response_wrong_all.json["auth"]  # type: ignore

    assert (
        response_wrong_user.json["message"]  # type: ignore
        == response_wrong_password.json["message"]  # type: ignore
        == response_wrong_all.json["message"]  # type: ignore
    )


def test_login_user_insufficient_fields(client: FlaskClient):
    """Testando erro se der campos insuficientes"""
    create_user(client=client, username="TEST_USERNAME_INSSUFICIENT_FIELDS")

    # Faltando "username"

    response_missing_user = client.post(
        "/users/login", json={"password": "TEST_PASSWORD"}
    )
    data_missing_user = response_missing_user.json

    assert response_missing_user.status_code == 401
    assert "user" in data_missing_user["error"]  # type: ignore

    # Faltando "password"

    response_missing_password = client.post(
        "/users/login", json={"username": "TEST_USERNAME_INSSUFICIENT_FIELDS"}
    )
    data_missing_password = response_missing_password.json

    assert response_missing_password.status_code == 401
    assert "password" in data_missing_password["error"]  # type: ignore

    # Faltando os campos necessários e campos não solicitados

    response_missing_necessary = client.post(
        "/users/login",
        json={"ERROR": "TEST_USERNAME_INSSUFICIENT_FIELDS", "ERRORA": "ERROR"},
    )
    data_missing_necessary = response_missing_necessary.json

    assert response_missing_necessary.status_code == 401
    assert (
        "user" in data_missing_necessary["error"]  # type: ignore
        and "password" in data_missing_necessary["error"]  # type: ignore
    )


def test_max_lenght_of_fields(client: FlaskClient):
    TEST_USERNAME = "TEST_USERNAME_MAX_LENGHT"
    # somente o campo user:
    create_user(client=client, username="TEST_USERNAME_FIELDS")
    response_user = client.post(
        "/users/login", json={"username": TEST_USERNAME * 14, "password": TEST_USERNAME}
    )

    # somente o campo password
    response_password = client.post(
        "/users/login", json={"username": TEST_USERNAME, "password": TEST_USERNAME * 14}
    )

    # Os dois campos

    response_all = client.post(
        "/users/login",
        json={"username": TEST_USERNAME * 14, "password": TEST_USERNAME * 14},
    )

    assert response_user.json.get("manyCharacters", 10) == True  # type: ignore
    assert response_password.json["manyCharacters"] == True  # type: ignore
    assert response_all.json.get("manyCharacters", response_all.json) == True  # type: ignore

    assert (
        "username" in response_user.json["details"]  # type: ignore
        and "password" not in response_user.json["details"]  # type: ignore
    )  # type: ignore
    assert (
        "password" in response_password.json["details"]  # type: ignore
        and "username" not in response_password.json["details"]  # type: ignore
    )  # type: ignore
    assert (
        "username" in response_all.json["details"]  # type: ignore
        and "password" in response_all.json["details"]  # type: ignore
    )  # type: ignore
