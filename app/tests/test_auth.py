from flask.testing import FlaskClient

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

    cookies = response.headers.getlist("Set-Cookie")
    
    acess_token = next((cookie for cookie in cookies if "acess_token" in cookie), None)
    refresh_token = next((cookie for cookie in cookies if "acess_token" in cookie), None)

    assert acess_token and refresh_token

    splitted_acess_token = acess_token.split(";")
    splitted_refresh_token = refresh_token.split(";")
    
    for cookie in ("Http-Only","SameSite=None","Secure"):
        assert f" {cookie}" in splitted_acess_token
        assert f" {cookie}" in splitted_refresh_token
    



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
        "user" in response_user.json["details"] # type: ignore
        and "password" not in response_user.json["details"] # type: ignore
    )  # type: ignore
    assert (
        "password" in response_password.json["details"] # type: ignore
        and "user" not in response_password.json["details"] # type: ignore
    )  # type: ignore
    assert (
        "user" in response_all.json["details"] # type: ignore
        and "password" in response_all.json["details"] # type: ignore
    )  # type: ignore

