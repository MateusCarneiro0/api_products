from flask.testing import FlaskClient
from ..auth.authentication import create_access_token
from ..utils.tests_utils import create_user,login_user,set_cookies_in_client, convert_cookies_in_tokens


def test_happy_path_cart_without_login(client: FlaskClient):
    """Testando o caminho feliz de adicionar um produto no carrinho sem login"""

    TEST_USERNAME = "TEST_USERNAME_HAPPY_CART"

    user = create_user(client=client, username=TEST_USERNAME)

    set_cookies_in_client(client=client)

    cart = client.get("/users/cart")

    assert cart.status_code == 200
    assert cart.json["cart"] == user.json["cart"] # type: ignore

    first_product = client.get("/products").json[0] # type: ignore
    assert first_product

    new_cart = client.post("/users/cart", json={"product":first_product})

    cart_response = client.get("/users/cart")

    assert new_cart.json["cart"] == cart_response.json["cart"] # type: ignore

def test_happy_path_cart_with_login(client: FlaskClient):
    """Testando o caminho feliz de adicionar um produto no carrinho com login"""

    TEST_USERNAME = "TEST_USERNAME_HAPPY_CART"

    user = login_user(client=client, username=TEST_USERNAME)

    set_cookies_in_client(client=client)

    cart = client.get("/users/cart")

    assert cart.status_code == 200
    assert cart.json["cart"] == user.json["cart"] # type: ignore

    first_product = client.get("/products").json[0] # type: ignore
    assert first_product

    new_cart = client.post("/users/cart", json={"product":first_product})

    cart_response = client.get("/users/cart")

    assert new_cart.json["cart"] == cart_response.json["cart"] # type: ignore    

def test_with_wrong_product(client: FlaskClient):
    """Testando se haverá erro se mandar um produto modificado"""

    TEST_USERNAME = "TEST_USERNAME_ERROR_PRODUCT"
    create_user(client=client,username=TEST_USERNAME)
    set_cookies_in_client(client=client)

    products = client.get("/products").json
    
    selected_product = products[0] # type: ignore
    selected_product.update({"quantity":9})

    cart = client.post("/users/cart", json={"product": selected_product})

    assert cart.status_code == 201
    assert cart.json["cart"][0] == selected_product # type: ignore

    wrong_product = products[1].update({"ERROR":"ERROR"}) # type: ignore
    wrong_response = client.post("/users/cart",json={"product":wrong_product})

    assert wrong_response.status_code == 400

    missing_field_product = selected_product.pop("nome")

    missing_field_response = client.post("/users/cart", json={"product":missing_field_product})

    assert missing_field_response.status_code == 400

    missing_id_product = selected_product.pop("id")
    missing_id_response = client.post("/users/cart", json={"product":missing_id_product})

    assert missing_id_response.status_code == 400

def test_wrong_authentication_acess_token(client: FlaskClient):
    """Testando erro de autenticação com token de acesso inválido"""
    TEST_USERNAME = "TEST_USERNAME_WRONG_ACESS"
    try:
        me_without_token_response = client.get("/users/me")
            
        assert me_without_token_response.status_code == 401
    except:
        pass
    
    create_user(client=client,username=TEST_USERNAME)

    set_cookies_in_client(client=client)

    client.set_cookie("acess_token")

    products = client.get("/products")

    assert products.status_code == 200

    me = client.get("/users/me")

    assert me.status_code == 401

    fake_acess_token, _ = create_access_token("error_id_error")

    client.set_cookie("acess_token", fake_acess_token)
    second_me = client.get("/users/me")

    assert second_me.status_code == 400

    

def test_wrong_authentication_refresh_token(client: FlaskClient):
    """Testando erro de autenticação com token de refresh inválido"""

    TEST_USERNAME = "TEST_USERNAME_WRONG_REFRESH"

    refresh_without_response = client.post("/users/refresh")

    assert refresh_without_response.status_code == 401

    create_user(client=client,username=TEST_USERNAME)

    set_cookies_in_client(client=client)

    client.set_cookie("refresh_token","ERROR")

    products = client.get("/products")

    assert products.status_code == 200

    me = client.get("/users/me")

    assert me.status_code == 200

    refresh_response = client.post("/users/refresh")

    assert refresh_response.status_code == 422

    create_user(client=client,username=TEST_USERNAME + "2")

    tokens = convert_cookies_in_tokens(client=client)
    
    set_cookies_in_client(client)

    client.post("/users/refresh")

    client.set_cookie("refresh_token", tokens["refresh_token"].value)

    wrong_response = client.post("/users/refresh")

    assert wrong_response.status_code == 422
    assert wrong_response.json["type_error"] == "invalid" # type: ignore






    
