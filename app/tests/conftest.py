import pytest
from ..app import create_app
from flask import Flask
from alembic.config import Config
from alembic.command import upgrade, downgrade
from ..scripts.products import populate_database


@pytest.fixture(scope="module")
def app(request: pytest.FixtureRequest):
    with_products = request.node.get_closest_marker("with_products")
    app = create_app()

    app.config.update(
        {
            "TESTING": True,
        }
    )

    config = Config("alembic.ini")

    upgrade(config=config, revision="head")
    if with_products:
        populate_database()

    yield app

    downgrade(config=config, revision="base")


@pytest.fixture
def client(app: Flask):
    client = app.test_client()

    return client
