"""Fixtures compartidas para la suite de pruebas con pytest."""

import pytest
from flask_jwt_extended import create_access_token

from app import create_app
from app.extensions import db
from app.models import ROLE_ADMIN, ROLE_USER, User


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


@pytest.fixture()
def create_user_record(app):
    """Factory fixture para insertar usuarios de prueba directamente en SQLite."""

    def _create_user(
        full_name: str = "Usuario Prueba",
        email: str = "usuario@ejemplo.com",
        password: str = "Clave1234",
        role: str = ROLE_USER,
        is_active: bool = True,
    ) -> User:
        user = User(
            full_name=full_name,
            email=email,
            role=role,
            is_active=is_active,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    return _create_user


@pytest.fixture()
def admin_user(create_user_record):
    """Usuario administrador activo para pruebas."""
    return create_user_record(
        full_name="Admin Principal",
        email="admin@helpdesk.local",
        password="Admin1234",
        role=ROLE_ADMIN,
        is_active=True,
    )


@pytest.fixture()
def regular_user(create_user_record):
    """Usuario estándar activo para pruebas."""
    return create_user_record(
        full_name="Usuario Estándar",
        email="cliente@helpdesk.local",
        password="User1234",
        role=ROLE_USER,
        is_active=True,
    )


@pytest.fixture()
def admin_headers(app, admin_user):
    """Encabezados Authorization Bearer para un administrador autenticado."""
    token = create_access_token(
        identity=str(admin_user.id),
        additional_claims={"role": admin_user.role},
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def user_headers(app, regular_user):
    """Encabezados Authorization Bearer para un usuario estándar autenticado."""
    token = create_access_token(
        identity=str(regular_user.id),
        additional_claims={"role": regular_user.role},
    )
    return {"Authorization": f"Bearer {token}"}
