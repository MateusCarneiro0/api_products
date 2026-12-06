from flask.testing import FlaskClient
from ..utils.tests_utils import create_user

TEST_USERNAME = "TEST_USER"


def test_create_new_user_happy(client: FlaskClient):
    """Testando o caminho feliz de criar um usuário"""

    response = client.post(
        "/users", json={"user": TEST_USERNAME, "password": "TEST_PASSWORD"}
    )

    assert response.status_code == 201

    data = response.json

    assert data["user"] == TEST_USERNAME  # type: ignore
    assert data["cart"] == []  # type: ignore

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


def test_create_new_user_insufficient_fields(client: FlaskClient):
    """Testando erro se der campos insuficientes"""

    # Faltar "user"

    response_missing_user = client.post("/users", json={"password": "TEST_PASSWORD"})
    data_missing_user = response_missing_user.json

    assert response_missing_user.status_code == 401
    assert "user" in data_missing_user["error"]  # type: ignore

    # Faltando "password"

    response_missing_password = client.post("/users", json={"user": TEST_USERNAME})
    data_missing_password = response_missing_password.json

    assert response_missing_password.status_code == 401
    assert "password" in data_missing_password["error"]  # type: ignore

    # Faltando os campos necessários e campos não solicitados

    response_missing_necessary = client.post(
        "/users", json={"ERROR": TEST_USERNAME, "ERRORA": "ERROR"}
    )
    data_missing_necessary = response_missing_necessary.json

    assert response_missing_necessary.status_code == 401
    assert (
        "user" in data_missing_necessary["error"]  # type: ignore
        and "password" in data_missing_necessary["error"]  # type: ignore
    )


def test_max_lenght_of_fields(client: FlaskClient):
    # somente o campo user:
    response_user = client.post(
        "/users", json={"user": TEST_USERNAME * 14, "password": TEST_USERNAME}
    )

    # somente o campo password
    response_password = client.post(
        "/users", json={"user": TEST_USERNAME, "password": TEST_USERNAME * 14}
    )

    # Os dois campos

    response_all = client.post(
        "/users", json={"user": TEST_USERNAME * 14, "password": TEST_USERNAME * 14}
    )

    assert response_user.json["manyCharacters"] == True  # type: ignore
    assert response_password.json["manyCharacters"] == True  # type: ignore
    assert response_all.json["manyCharacters"] == True  # type: ignore

    assert (
        "user" in response_user.json["details"]  # type: ignore
        and "password" not in response_user.json["details"]  # type: ignore
    )  # type: ignore
    assert (
        "password" in response_password.json["details"]  # type: ignore
        and "user" not in response_password.json["details"]  # type: ignore
    )  # type: ignore
    assert (
        "user" in response_all.json["details"]  # type: ignore
        and "password" in response_all.json["details"]  # type: ignore
    )  # type: ignore


def testing_repeated_username(client: FlaskClient):
    """Testando erro de usuários repetidos"""

    first_user = create_user(client=client, username="TEST_USERNAME_DATA")

    assert first_user.status_code == 201

    assert first_user.json["user"] == "TEST_USERNAME_DATA"  # type: ignore

    second_response = create_user(client=client, username="TEST_USERNAME_DATA")

    assert second_response.json["hasRepeated"]  # type: ignore
