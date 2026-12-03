"""Pruebas automatizadas del módulo Dashboard y métricas estadísticas."""


def test_dashboard_requires_admin_role(client, admin_headers, user_headers):
    """Solo administradores autenticados pueden consultar /api/dashboard/stats."""
    assert client.get("/api/dashboard/stats").status_code == 401
    assert client.get("/api/dashboard/stats", headers=user_headers).status_code == 403

    resp = client.get("/api/dashboard/stats", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.get_json()["data"]
    assert data["users"]["total"] == 2
    assert data["messages"]["match_rate"] == 0.0
    assert data["messages"]["average_confidence"] == 0.0
    assert data["top_questions"] == []
    assert data["questions_by_category"] == []


def test_dashboard_stats_reflect_real_sqlite_activity(
    client, admin_headers, user_headers, create_user_record
):
    """Las estadísticas reflejan conteos reales, tasa de acierto y top preguntas."""
    create_user_record(
        full_name="Usuario Inactivo",
        email="inactivo@helpdesk.local",
        password="User1234",
        is_active=False,
    )

    cat_acc = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "Accesos"},
    ).get_json()["data"]["category"]
    cat_empty = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "Sin Preguntas", "is_active": False},
    ).get_json()["data"]["category"]

    q1 = client.post(
        "/api/questions",
        headers=admin_headers,
        json={
            "category_id": cat_acc["id"],
            "title": "¿Cómo restablecer mi contraseña?",
            "keywords": "contraseña, clave",
        },
    ).get_json()["data"]["question"]
    client.post(
        f"/api/questions/{q1['id']}/alternatives",
        headers=admin_headers,
        json={"text": "Olvidé mi clave de ingreso"},
    )
    client.post(
        f"/api/questions/{q1['id']}/answers",
        headers=admin_headers,
        json={"content": "Usa el enlace de recuperación.", "is_primary": True},
    )

    q2 = client.post(
        "/api/questions",
        headers=admin_headers,
        json={
            "category_id": cat_acc["id"],
            "title": "¿Cuál es el horario de soporte?",
            "keywords": "horario, soporte",
        },
    ).get_json()["data"]["question"]
    client.post(
        f"/api/questions/{q2['id']}/answers",
        headers=admin_headers,
        json={"content": "Lunes a viernes de 8:00 a 18:00.", "is_primary": True},
    )

    # Conversación 1 (cerrada): 2 aciertos a q1 y 1 fallback sin coincidencia
    c1_resp = client.post(
        "/api/chatbot/ask",
        headers=user_headers,
        json={"message": "¿Cómo restablecer mi contraseña?"},
    )
    c1_id = c1_resp.get_json()["data"]["conversation"]["id"]
    client.post(
        "/api/chatbot/ask",
        headers=user_headers,
        json={"conversation_id": c1_id, "message": "Olvidé mi clave de ingreso"},
    )
    client.post(
        "/api/chatbot/ask",
        headers=user_headers,
        json={"conversation_id": c1_id, "message": "menú cafetería edificio central"},
    )
    client.patch(f"/api/conversations/{c1_id}/close", headers=user_headers)

    # Conversación 2 (abierta): 1 acierto a q2
    client.post(
        "/api/chatbot/ask",
        headers=user_headers,
        json={"message": "¿Cuál es el horario de soporte?"},
    )

    stats_resp = client.get("/api/dashboard/stats", headers=admin_headers)
    assert stats_resp.status_code == 200
    stats = stats_resp.get_json()["data"]

    assert stats["users"] == {
        "total": 3,
        "active": 2,
        "admins": 1,
        "regular_users": 2,
    }
    assert stats["knowledge_base"] == {
        "categories_total": 2,
        "categories_active": 1,
        "questions_total": 2,
        "questions_active": 2,
        "alternatives_total": 1,
        "answers_total": 2,
        "answers_active": 2,
    }
    assert stats["conversations"] == {
        "total": 2,
        "open": 1,
        "closed": 1,
    }
    assert stats["messages"]["total"] == 8
    assert stats["messages"]["from_users"] == 4
    assert stats["messages"]["from_bot"] == 4
    assert stats["messages"]["matched_responses"] == 3
    assert stats["messages"]["unmatched_responses"] == 1
    assert stats["messages"]["match_rate"] == 75.0
    assert stats["messages"]["average_confidence"] > 0.7

    assert len(stats["top_questions"]) == 2
    assert stats["top_questions"][0]["question_id"] == q1["id"]
    assert stats["top_questions"][0]["hits"] == 2
    assert stats["top_questions"][1]["question_id"] == q2["id"]
    assert stats["top_questions"][1]["hits"] == 1

    by_cat = {row["category_id"]: row["total_questions"] for row in stats["questions_by_category"]}
    assert by_cat[cat_acc["id"]] == 2
    assert by_cat[cat_empty["id"]] == 0
