import pytest
from ..app import create_app
from flask import Flask
from alembic.config import Config
from alembic.command import upgrade,downgrade


@pytest.fixture(scope="module")
def app():
    app = create_app()

    app.config.update({
        "TESTING":True,

    })

    config = Config("alembic.ini")

    upgrade(config=config,revision="head")
    
    yield app

    downgrade(config=config,revision="base")

@pytest.fixture()
def client(app: Flask):
    client = app.test_client()

    return client

