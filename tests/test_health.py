"""Pruebas iniciales de configuración, estado del servidor y manejo de errores."""


def test_app_testing_config(app):
    """Verifica que el entorno de pruebas utilice SQLite en memoria."""
    assert app.config["TESTING"] is True
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"


def test_health_endpoint(client):
    """Verifica que GET /api/health responda 200 con la estructura esperada."""
    response = client.get("/api/health")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["success"] is True
    assert payload["message"] == "Servicio activo"
    assert payload["data"]["status"] == "ok"
    assert payload["data"]["service"] == "HelpDesk AI"


def test_not_found_returns_json_error(client):
    """Verifica que una ruta API inexistente devuelva 404 en formato JSON."""
    response = client.get("/api/ruta-inexistente")

    assert response.status_code == 404
    payload = response.get_json()
    assert payload["success"] is False
    assert "no encontrada" in payload["message"].lower()


def test_frontend_index_loads(client):
    """Verifica que la página principal HTML del frontend se sirva correctamente."""
    response = client.get("/")

    assert response.status_code == 200
    assert b"HelpDesk AI" in response.data
