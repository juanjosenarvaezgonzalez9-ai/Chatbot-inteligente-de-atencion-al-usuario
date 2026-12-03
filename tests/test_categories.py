"""Pruebas automatizadas del módulo de Categorías."""

from app.extensions import db
from app.models import Category


def test_categories_require_auth_and_admin_for_mutations(client, admin_headers, user_headers):
    """Cualquier usuario autenticado puede leer categorías, pero solo admin modifica."""
    # Sin token -> 401 en todas las operaciones
    assert client.get("/api/categories").status_code == 401
    assert client.get("/api/categories/1").status_code == 401
    assert client.post("/api/categories", json={"name": "Soporte"}).status_code == 401
    assert client.put("/api/categories/1", json={"name": "Redes"}).status_code == 401
    assert client.delete("/api/categories/1").status_code == 401

    # Crear categoría como administrador para validar lectura del usuario
    created = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "Facturación", "description": "Consultas sobre pagos y facturas"},
    )
    assert created.status_code == 201
    cat_id = created.get_json()["data"]["category"]["id"]

    # Usuario estándar puede listar y ver detalle
    assert client.get("/api/categories", headers=user_headers).status_code == 200
    assert client.get(f"/api/categories/{cat_id}", headers=user_headers).status_code == 200

    # Usuario estándar recibe 403 al intentar crear, editar o desactivar
    assert (
        client.post(
            "/api/categories",
            headers=user_headers,
            json={"name": "Otra"},
        ).status_code
        == 403
    )
    assert (
        client.put(
            f"/api/categories/{cat_id}",
            headers=user_headers,
            json={"name": "Modificada"},
        ).status_code
        == 403
    )
    assert client.delete(f"/api/categories/{cat_id}", headers=user_headers).status_code == 403


def test_admin_crud_and_filters_for_categories(client, admin_headers):
    """Flujo CRUD completo conectado a SQLite y filtros de búsqueda/estado."""
    cat1 = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "  Soporte   Técnico ", "description": "Errores y acceso al sistema"},
    )
    assert cat1.status_code == 201
    cat1_data = cat1.get_json()["data"]["category"]
    assert cat1_data["name"] == "Soporte Técnico"
    assert cat1_data["is_active"] is True

    cat2 = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "Cuentas", "description": "Registro y contraseñas", "is_active": False},
    )
    assert cat2.status_code == 201

    # Listado ordenado alfabéticamente ("Cuentas" antes de "Soporte Técnico")
    all_resp = client.get("/api/categories", headers=admin_headers)
    assert all_resp.status_code == 200
    all_data = all_resp.get_json()["data"]
    assert all_data["total"] == 2
    assert [c["name"] for c in all_data["categories"]] == ["Cuentas", "Soporte Técnico"]

    # Filtro por estado activo y texto
    active_resp = client.get("/api/categories?is_active=true", headers=admin_headers)
    assert active_resp.status_code == 200
    assert active_resp.get_json()["data"]["total"] == 1

    search_resp = client.get("/api/categories?search=contraseñas", headers=admin_headers)
    assert search_resp.status_code == 200
    assert search_resp.get_json()["data"]["categories"][0]["name"] == "Cuentas"

    # Actualizar categoría
    cat1_id = cat1_data["id"]
    upd_resp = client.put(
        f"/api/categories/{cat1_id}",
        headers=admin_headers,
        json={"name": "Mesa de Ayuda", "description": ""},
    )
    assert upd_resp.status_code == 200
    updated = upd_resp.get_json()["data"]["category"]
    assert updated["name"] == "Mesa de Ayuda"
    assert updated["description"] is None

    # Desactivar lógicamente
    del_resp = client.delete(f"/api/categories/{cat1_id}", headers=admin_headers)
    assert del_resp.status_code == 200
    assert del_resp.get_json()["data"]["category"]["is_active"] is False

    stored = db.session.get(Category, cat1_id)
    assert stored is not None
    assert stored.is_active is False


def test_category_validations_and_edge_cases(client, admin_headers):
    """Valida unicidad case-insensitive, tipos de datos y recursos inexistentes."""
    c1 = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "Accesos"},
    )
    assert c1.status_code == 201
    c1_id = c1.get_json()["data"]["category"]["id"]

    c2 = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "Horarios"},
    )
    assert c2.status_code == 201
    c2_id = c2.get_json()["data"]["category"]["id"]

    # Duplicado sin importar mayúsculas/minúsculas al crear y al editar
    dup_create = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "accesos"},
    )
    assert dup_create.status_code == 409

    dup_update = client.put(
        f"/api/categories/{c2_id}",
        headers=admin_headers,
        json={"name": "ACCESOS"},
    )
    assert dup_update.status_code == 409

    # Validaciones de formato y campos obligatorios
    assert (
        client.post("/api/categories", headers=admin_headers, json={"name": "A"}).status_code
        == 400
    )
    assert (
        client.post(
            "/api/categories",
            headers=admin_headers,
            json={"name": "Válida", "description": 123},
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/categories",
            headers=admin_headers,
            json={"name": "Válida", "is_active": "si"},
        ).status_code
        == 400
    )
    assert (
        client.put(
            f"/api/categories/{c1_id}",
            headers=admin_headers,
            json={"otro": "valor"},
        ).status_code
        == 400
    )
    assert client.get("/api/categories?is_active=invalido", headers=admin_headers).status_code == 400

    # 404 para IDs inexistentes
    assert client.get("/api/categories/99999", headers=admin_headers).status_code == 404
    assert client.put("/api/categories/99999", headers=admin_headers, json={"name": "Otra"}).status_code == 404
    assert client.delete("/api/categories/99999", headers=admin_headers).status_code == 404


def test_frontend_categories_page_loads(client):
    """Verifica que la vista HTML de categorías cargue correctamente."""
    response = client.get("/pages/categories.html")
    assert response.status_code == 200
    assert b"HelpDesk AI" in response.data
