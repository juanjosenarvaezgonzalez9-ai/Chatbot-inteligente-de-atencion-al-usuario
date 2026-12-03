"""Pruebas automatizadas para autorización por roles y CRUD de usuarios."""

from app.extensions import db
from app.models import ROLE_ADMIN, ROLE_USER, User


def test_users_endpoints_require_authentication_and_admin_role(client, user_headers, admin_user):
    """Solo usuarios autenticados con rol 'administrador' pueden operar /api/users."""
    endpoints = [
        ("GET", "/api/users", None),
        ("POST", "/api/users", {"full_name": "Nuevo", "email": "n@e.com", "password": "Clave1234"}),
        ("GET", f"/api/users/{admin_user.id}", None),
        ("PUT", f"/api/users/{admin_user.id}", {"full_name": "Cambio"}),
        ("DELETE", f"/api/users/{admin_user.id}", None),
    ]

    for method, url, body in endpoints:
        unauth_resp = client.open(url, method=method, json=body)
        assert unauth_resp.status_code == 401

        user_resp = client.open(url, method=method, json=body, headers=user_headers)
        assert user_resp.status_code == 403


def test_admin_can_list_and_filter_users(client, admin_headers, admin_user, regular_user, create_user_record):
    """El administrador puede listar y filtrar por rol, estado y búsqueda de texto."""
    create_user_record(
        full_name="Laura Inactiva",
        email="laura@helpdesk.local",
        password="Clave1234",
        role=ROLE_USER,
        is_active=False,
    )

    all_resp = client.get("/api/users", headers=admin_headers)
    assert all_resp.status_code == 200
    assert all_resp.get_json()["data"]["total"] == 3

    admin_only = client.get("/api/users?role=administrador", headers=admin_headers)
    assert admin_only.status_code == 200
    assert admin_only.get_json()["data"]["total"] == 1

    inactive_only = client.get("/api/users?is_active=false", headers=admin_headers)
    assert inactive_only.status_code == 200
    assert inactive_only.get_json()["data"]["total"] == 1

    search_resp = client.get("/api/users?search=laura", headers=admin_headers)
    assert search_resp.status_code == 200
    assert search_resp.get_json()["data"]["users"][0]["email"] == "laura@helpdesk.local"

    invalid_filter = client.get("/api/users?is_active=talvez", headers=admin_headers)
    assert invalid_filter.status_code == 400


def test_admin_crud_create_read_update_and_deactivate_user(client, admin_headers):
    """Flujo completo CRUD conectado a SQLite para gestión de usuarios."""
    create_resp = client.post(
        "/api/users",
        headers=admin_headers,
        json={
            "full_name": "Sofía Martínez",
            "email": "sofia@helpdesk.local",
            "password": "Sofia1234",
            "role": ROLE_ADMIN,
            "is_active": True,
        },
    )
    assert create_resp.status_code == 201
    created_user = create_resp.get_json()["data"]["user"]
    user_id = created_user["id"]
    assert created_user["role"] == ROLE_ADMIN
    assert "password_hash" not in created_user

    detail_resp = client.get(f"/api/users/{user_id}", headers=admin_headers)
    assert detail_resp.status_code == 200
    assert detail_resp.get_json()["data"]["user"]["email"] == "sofia@helpdesk.local"

    update_resp = client.put(
        f"/api/users/{user_id}",
        headers=admin_headers,
        json={
            "full_name": "Sofía M. Actualizada",
            "role": ROLE_USER,
            "password": "NuevaClave2026",
        },
    )
    assert update_resp.status_code == 200
    updated_data = update_resp.get_json()["data"]["user"]
    assert updated_data["full_name"] == "Sofía M. Actualizada"
    assert updated_data["role"] == ROLE_USER

    stored = db.session.get(User, user_id)
    assert stored.check_password("NuevaClave2026") is True

    delete_resp = client.delete(f"/api/users/{user_id}", headers=admin_headers)
    assert delete_resp.status_code == 200
    assert delete_resp.get_json()["data"]["user"]["is_active"] is False


def test_admin_validations_and_self_protection(client, admin_headers, admin_user, regular_user):
    """Impide auto-desactivación, auto-degradación, duplicados y IDs inexistentes."""
    self_deactivate = client.delete(f"/api/users/{admin_user.id}", headers=admin_headers)
    assert self_deactivate.status_code == 400

    self_demote = client.put(
        f"/api/users/{admin_user.id}",
        headers=admin_headers,
        json={"role": ROLE_USER},
    )
    assert self_demote.status_code == 400

    self_disable_put = client.put(
        f"/api/users/{admin_user.id}",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert self_disable_put.status_code == 400

    dup_email = client.put(
        f"/api/users/{regular_user.id}",
        headers=admin_headers,
        json={"email": admin_user.email},
    )
    assert dup_email.status_code == 409

    empty_update = client.put(
        f"/api/users/{regular_user.id}",
        headers=admin_headers,
        json={"campo_inexistente": "valor"},
    )
    assert empty_update.status_code == 400

    missing = client.get("/api/users/99999", headers=admin_headers)
    assert missing.status_code == 404


def test_frontend_auth_and_users_pages_load(client):
    """Verifica que las vistas HTML de autenticación y usuarios carguen con HTTP 200."""
    auth_page = client.get("/pages/auth.html")
    assert auth_page.status_code == 200
    assert b"HelpDesk AI" in auth_page.data

    users_page = client.get("/pages/users.html")
    assert users_page.status_code == 200
    assert b"HelpDesk AI" in users_page.data
