from flask.testing import FlaskClient
import pytest

pytestmark = pytest.mark.with_products


def test_products(client: FlaskClient):
    """Testando o caminho feliz da rota que retorna os produtos"""

    response = client.get("/products")
    data = response.json

    assert response.status_code == 200
    assert data[0] == {  # type: ignore
        "nome": "Maçã Fuji",
        "descricao": "Maçã fresca, doce e crocante. Excelente para lanches saudáveis e preparo de sucos.",
        "imagem": "/products/maca.png",
        "alias": "Fuji Apple",
        "categorias": ["frutas", "frescos"],
        "preco": 8.9,
        "link": "https://pt.wikipedia.org/wiki/Fuji_(ma%C3%A7%C3%A3)",
        "categoria": "kg",
        "id": "ow7FDsA0hfg",
    }


def test_products_specific(client: FlaskClient):
    """Testando o caminho feliz da rota que pega um produto específico"""

    response = client.get("/products/76GtRAUDn1E")
    data = response.json

    assert data == {
        "nome": "Cúrcuma em Pó Puro",
        "descricao": "Açafrão-da-terra natural com potentes propriedades anti-inflamatórias.",
        "imagem": "/products/curcuma.png",
        "alias": "Turmeric Powder",
        "categorias": ["granel", "temperos", "naturais"],
        "preco": 14.5,
        "link": "https://pt.wikipedia.org/wiki/C%C3%BArcuma",
        "categoria": "kg",
        "id": "76GtRAUDn1E",
    }
    assert response.status_code == 200


def test_products_wrong_id(client: FlaskClient):
    """Testando se retorna 404 se o id não existir na rota"""
    response = client.get("/products/ERROR")

    assert response.status_code == 404

    data = response.json

    assert data["error"] == "product not found"  # type: ignore


def test_products_with_limit(client: FlaskClient):
    """Testando se o limit especifica a quantidade de produtos"""

    response = client.get("/products", query_string={"limit": 15})
    data = response.json

    assert len(data) == 15  # type: ignore
    assert response.status_code == 200


def test_products_with_query(client: FlaskClient):
    """Testando a query(caminho feliz) da rota que retorna os produtos"""

    response = client.get("/products", query_string={"q": "semente"})
    data = response.json

    assert len(data) == 3  # type: ignore
    assert response.status_code == 200


def test_products_query_wrong(client: FlaskClient):
    """Testando quando a query não existe nos produtos"""

    response = client.get("/products", query_string={"q": "ERROR_NOT_EXISTS"})

    assert response.status_code == 200
    assert len(response.json) == 0  # type: ignore
