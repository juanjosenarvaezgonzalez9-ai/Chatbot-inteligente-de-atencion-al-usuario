"""Pruebas de integración de extremo a extremo y carga completa del frontend."""


def test_all_frontend_pages_and_assets_load(client):
    """Verifica que todas las páginas HTML y archivos estáticos respondan HTTP 200."""
    pages = [
        "/",
        "/pages/auth.html",
        "/pages/users.html",
        "/pages/categories.html",
        "/pages/knowledge.html",
        "/pages/chat.html",
        "/pages/dashboard.html",
    ]
    for path in pages:
        resp = client.get(path)
        assert resp.status_code == 200, f"Fallo cargando vista {path}"
        assert b"HelpDesk AI" in resp.data

    assets = [
        "/assets/css/styles.css",
        "/assets/js/api.js",
        "/assets/js/navbar.js",
        "/assets/js/app.js",
        "/assets/js/auth.js",
        "/assets/js/users.js",
        "/assets/js/categories.js",
        "/assets/js/knowledge.js",
        "/assets/js/chat.js",
        "/assets/js/dashboard.js",
    ]
    for path in assets:
        resp = client.get(path)
        assert resp.status_code == 200, f"Fallo cargando recurso {path}"


def test_full_application_end_to_end_flow(client, admin_headers):
    """Flujo integrado completo: Base de conocimiento -> Usuario -> Chatbot -> Dashboard."""
    # 1. Administrador crea categoría, pregunta frecuente, alternativa y respuesta
    cat_resp = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "Mesa de Ayuda", "description": "Soporte general"},
    )
    assert cat_resp.status_code == 201
    cat_id = cat_resp.get_json()["data"]["category"]["id"]

    q_resp = client.post(
        "/api/questions",
        headers=admin_headers,
        json={
            "category_id": cat_id,
            "title": "¿Cómo cambio mi clave de acceso?",
            "keywords": "clave, contraseña, acceso",
        },
    )
    assert q_resp.status_code == 201
    q_id = q_resp.get_json()["data"]["question"]["id"]

    assert (
        client.post(
            f"/api/questions/{q_id}/alternatives",
            headers=admin_headers,
            json={"text": "Necesito actualizar mi contraseña"},
        ).status_code
        == 201
    )
    assert (
        client.post(
            f"/api/questions/{q_id}/answers",
            headers=admin_headers,
            json={
                "content": "Ingresa a Perfil > Seguridad y selecciona Cambiar contraseña.",
                "is_primary": True,
            },
        ).status_code
        == 201
    )

    # 2. Usuario final se registra e inicia sesión
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "full_name": "Mateo Rojas",
            "email": "mateo@helpdesk.local",
            "password": "Mateo2026",
        },
    )
    assert reg_resp.status_code == 201

    login_resp = client.post(
        "/api/auth/login",
        json={"email": "mateo@helpdesk.local", "password": "Mateo2026"},
    )
    assert login_resp.status_code == 200
    user_token = login_resp.get_json()["data"]["access_token"]
    user_headers = {"Authorization": f"Bearer {user_token}"}

    # 3. Búsqueda inteligente previa sin crear conversación
    search_resp = client.get("/api/chatbot/search?q=contraseña", headers=user_headers)
    assert search_resp.status_code == 200
    assert search_resp.get_json()["data"]["total"] == 1

    # 4. Usuario consulta al chatbot (acierto por alternativa) y luego consulta sin coincidencia
    ask1 = client.post(
        "/api/chatbot/ask",
        headers=user_headers,
        json={"message": "Necesito actualizar mi contraseña"},
    )
    assert ask1.status_code == 200
    ask1_data = ask1.get_json()["data"]
    assert ask1_data["matched"] is True
    assert "Perfil > Seguridad" in ask1_data["bot_message"]["content"]
    conv_id = ask1_data["conversation"]["id"]

    ask2 = client.post(
        "/api/chatbot/ask",
        headers=user_headers,
        json={
            "conversation_id": conv_id,
            "message": "menú de almuerzo cafetería campus",
        },
    )
    assert ask2.status_code == 200
    assert ask2.get_json()["data"]["matched"] is False

    # 5. Usuario consulta historial de mensajes y cierra la conversación
    conv_detail = client.get(f"/api/conversations/{conv_id}", headers=user_headers)
    assert conv_detail.status_code == 200
    assert conv_detail.get_json()["data"]["conversation"]["messages_count"] == 4

    close_resp = client.patch(f"/api/conversations/{conv_id}/close", headers=user_headers)
    assert close_resp.status_code == 200
    assert close_resp.get_json()["data"]["conversation"]["status"] == "cerrada"

    # 6. Administrador verifica estadísticas consolidadas en Dashboard
    stats_resp = client.get("/api/dashboard/stats", headers=admin_headers)
    assert stats_resp.status_code == 200
    stats = stats_resp.get_json()["data"]
    assert stats["knowledge_base"]["questions_active"] == 1
    assert stats["conversations"]["closed"] == 1
    assert stats["messages"]["from_bot"] == 2
    assert stats["messages"]["matched_responses"] == 1
    assert stats["messages"]["match_rate"] == 50.0
    assert stats["top_questions"][0]["question_id"] == q_id
    assert stats["top_questions"][0]["hits"] == 1
