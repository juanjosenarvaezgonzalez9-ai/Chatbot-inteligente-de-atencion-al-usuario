"""Fixtures compartidas para la suite de pruebas con pytest."""

import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app():
    """Crea una instancia de la aplicación configurada para pruebas en memoria."""
    application = create_app("testing")

    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Cliente HTTP de pruebas de Flask."""
    return app.test_client()
