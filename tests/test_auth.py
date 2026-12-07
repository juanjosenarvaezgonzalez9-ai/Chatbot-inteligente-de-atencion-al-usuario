"""Pruebas automatizadas del módulo de autenticación (JWT y hashing)."""

from app.extensions import db
from app.models import ROLE_USER, User


def test_register_hashes_password_and_forces_user_role(client, app):
    """El registro público guarda hash seguro y fuerza rol 'usuario'."""
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "  Carlos   Pérez  ",
            "email": "Carlos@Ejemplo.com ",
            "password": "MiClave2026",
            "role": "administrador",
        },
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload["success"] is True
    assert payload["data"]["access_token"]

    user_data = payload["data"]["user"]
    assert user_data["full_name"] == "Carlos Pérez"
    assert user_data["email"] == "carlos@ejemplo.com"
    assert user_data["role"] == ROLE_USER
    assert "password_hash" not in user_data

    stored = db.session.scalar(db.select(User).where(User.email == "carlos@ejemplo.com"))
    assert stored is not None
    assert stored.password_hash != "MiClave2026"
    assert stored.check_password("MiClave2026") is True


def test_register_rejects_duplicate_email(client, regular_user):
    """No permite registrar dos usuarios con el mismo correo."""
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "Otro Usuario",
            "email": regular_user.email.upper(),
            "password": "Clave1234",
        },
    )

    assert response.status_code == 409
    assert response.get_json()["success"] is False


def test_register_validations(client):
    """Valida formato de JSON, nombre, correo y fortaleza de contraseña."""
    invalid_cases = [
        {"full_name": "A", "email": "valido@ejemplo.com", "password": "Clave1234"},
        {"full_name": "Ana López", "email": "correo-invalido", "password": "Clave1234"},
        {"full_name": "Ana López", "email": "ana@ejemplo.com", "password": "sinnumeros"},
        {"full_name": "Ana López", "email": "ana@ejemplo.com", "password": "12345678"},
        {"full_name": "Ana López", "email": "ana@ejemplo.com", "password": "Ab1"},
    ]

    for body in invalid_cases:
        resp = client.post("/api/auth/register", json=body)
        assert resp.status_code == 400
        assert resp.get_json()["success"] is False

    non_json = client.post("/api/auth/register", data="texto plano")
    assert non_json.status_code == 400


def test_login_success_and_me_endpoint(client, regular_user):
    """Un usuario activo puede iniciar sesión y consultar /api/auth/me."""
    login_resp = client.post(
        "/api/auth/login",
        json={"email": regular_user.email, "password": "User1234"},
    )

    assert login_resp.status_code == 200
    token = login_resp.get_json()["data"]["access_token"]

    me_resp = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.get_json()["data"]["user"]["email"] == regular_user.email


def test_login_invalid_credentials_and_inactive_user(client, create_user_record):
    """Rechaza contraseñas erróneas (401) y usuarios desactivados (403)."""
    create_user_record(
        full_name="Usuario Inactivo",
        email="inactivo@helpdesk.local",
        password="Clave1234",
        is_active=False,
    )

    bad_pass = client.post(
        "/api/auth/login",
        json={"email": "inactivo@helpdesk.local", "password": "Wrong1234"},
    )
    assert bad_pass.status_code == 401

    unknown_user = client.post(
        "/api/auth/login",
        json={"email": "noexiste@helpdesk.local", "password": "Clave1234"},
    )
    assert unknown_user.status_code == 401

    inactive_resp = client.post(
        "/api/auth/login",
        json={"email": "inactivo@helpdesk.local", "password": "Clave1234"},
    )
    assert inactive_resp.status_code == 403


def test_me_requires_valid_active_user_token(client, regular_user, user_headers):
    """Bloquea acceso sin token, con token inválido o si el usuario fue desactivado."""
    no_token = client.get("/api/auth/me")
    assert no_token.status_code == 401

    bad_token = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer token-invalido"},
    )
    assert bad_token.status_code == 401

    regular_user.is_active = False
    db.session.commit()

    deactivated_resp = client.get("/api/auth/me", headers=user_headers)
    assert deactivated_resp.status_code == 401


def test_forgot_and_reset_password_flow(client):
    """Permite solicitar recuperación de contraseña y restablecerla con el token emitido."""
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Usuario Recuperación",
            "email": "recuperar@helpdesk.local",
            "password": "Password123",
        },
    )
    assert reg.status_code == 201

    forgot = client.post(
        "/api/auth/forgot-password",
        json={"email": "recuperar@helpdesk.local"},
    )
    assert forgot.status_code == 200
    reset_token = forgot.get_json()["data"]["reset_token"]
    assert reset_token

    reset = client.post(
        "/api/auth/reset-password",
        json={"token": reset_token, "new_password": "NewPassword456"},
    )
    assert reset.status_code == 200

    login_new = client.post(
        "/api/auth/login",
        json={"email": "recuperar@helpdesk.local", "password": "NewPassword456"},
    )
    assert login_new.status_code == 200
