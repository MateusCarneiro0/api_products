from flask.testing import FlaskClient

def test_products(client: FlaskClient):
    response = client.get("/products")
    data = response.json

    assert response.status_code == 200
    assert data[0] == {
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
    
