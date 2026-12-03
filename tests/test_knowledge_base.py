"""Pruebas automatizadas para Preguntas frecuentes, Alternativas y Respuestas."""

from app.extensions import db
from app.models import AlternativeQuestion, Answer, Category, Question


def _create_category(client, admin_headers, name="Soporte Técnico", is_active=True):
    resp = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": name, "is_active": is_active},
    )
    assert resp.status_code == 201
    return resp.get_json()["data"]["category"]


def test_knowledge_base_authorization(client, admin_headers, user_headers):
    """Sin token devuelve 401; usuario estándar solo puede leer (403 en mutaciones)."""
    cat = _create_category(client, admin_headers)
    q_resp = client.post(
        "/api/questions",
        headers=admin_headers,
        json={"category_id": cat["id"], "title": "¿Cómo restablecer mi contraseña?"},
    )
    assert q_resp.status_code == 201
    q_id = q_resp.get_json()["data"]["question"]["id"]

    # Sin autenticación -> 401
    assert client.get("/api/questions").status_code == 401
    assert client.post("/api/questions", json={}).status_code == 401
    assert client.get(f"/api/questions/{q_id}/alternatives").status_code == 401
    assert client.get("/api/answers").status_code == 401

    # Usuario estándar lee sin problemas -> 200
    assert client.get("/api/questions", headers=user_headers).status_code == 200
    assert client.get(f"/api/questions/{q_id}", headers=user_headers).status_code == 200
    assert (
        client.get(f"/api/questions/{q_id}/alternatives", headers=user_headers).status_code == 200
    )
    assert client.get(f"/api/questions/{q_id}/answers", headers=user_headers).status_code == 200
    assert client.get("/api/answers", headers=user_headers).status_code == 200

    # Usuario estándar recibe 403 al intentar modificar base de conocimiento
    assert (
        client.post(
            "/api/questions",
            headers=user_headers,
            json={"category_id": cat["id"], "title": "Pregunta usuario"},
        ).status_code
        == 403
    )
    assert (
        client.put(
            f"/api/questions/{q_id}",
            headers=user_headers,
            json={"title": "Modificada"},
        ).status_code
        == 403
    )
    assert client.delete(f"/api/questions/{q_id}", headers=user_headers).status_code == 403
    assert (
        client.post(
            f"/api/questions/{q_id}/alternatives",
            headers=user_headers,
            json={"text": "Olvidé mi clave"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/answers",
            headers=user_headers,
            json={"question_id": q_id, "content": "Respuesta no permitida"},
        ).status_code
        == 403
    )


def test_questions_crud_filters_and_validations(client, admin_headers, admin_user):
    """CRUD completo de preguntas frecuentes con categorías, keywords y validaciones."""
    cat_active = _create_category(client, admin_headers, name="Accesos", is_active=True)
    cat_other = _create_category(client, admin_headers, name="Facturación", is_active=True)
    cat_inactive = _create_category(client, admin_headers, name="Archivo", is_active=False)

    # Crear pregunta con keywords como lista (deduplicadas)
    create_resp = client.post(
        "/api/questions",
        headers=admin_headers,
        json={
            "category_id": cat_active["id"],
            "title": "  ¿Cómo   recuperar mi acceso?  ",
            "keywords": ["acceso", "clave", "Clave", "contraseña"],
        },
    )
    assert create_resp.status_code == 201
    q_data = create_resp.get_json()["data"]["question"]
    q_id = q_data["id"]
    assert q_data["title"] == "¿Cómo recuperar mi acceso?"
    assert q_data["category_name"] == "Accesos"
    assert q_data["created_by"] == admin_user.id
    assert q_data["keywords_list"] == ["acceso", "clave", "contraseña"]

    # Segunda pregunta en otra categoría con keywords tipo string
    q2_resp = client.post(
        "/api/questions",
        headers=admin_headers,
        json={
            "category_id": cat_other["id"],
            "title": "¿Dónde descargo mi factura?",
            "keywords": "factura, pdf, recibo",
            "is_active": False,
        },
    )
    assert q2_resp.status_code == 201

    # Filtros combinados
    by_cat = client.get(f"/api/questions?category_id={cat_active['id']}", headers=admin_headers)
    assert by_cat.status_code == 200
    assert by_cat.get_json()["data"]["total"] == 1

    by_search = client.get("/api/questions?search=recibo", headers=admin_headers)
    assert by_search.status_code == 200
    assert by_search.get_json()["data"]["total"] == 1

    by_active = client.get("/api/questions?is_active=true", headers=admin_headers)
    assert by_active.status_code == 200
    assert by_active.get_json()["data"]["total"] == 1

    # Validaciones de creación y edición
    assert (
        client.post(
            "/api/questions",
            headers=admin_headers,
            json={"category_id": cat_active["id"], "title": "¿cómo recuperar mi acceso?"},
        ).status_code
        == 409
    )
    assert (
        client.post(
            "/api/questions",
            headers=admin_headers,
            json={"category_id": 99999, "title": "Pregunta sin categoría"},
        ).status_code
        == 404
    )
    assert (
        client.post(
            "/api/questions",
            headers=admin_headers,
            json={"category_id": cat_inactive["id"], "title": "Pregunta en categoría inactiva"},
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/questions",
            headers=admin_headers,
            json={"category_id": True, "title": "Categoría booleana"},
        ).status_code
        == 400
    )

    # Actualización y desactivación lógica
    upd_resp = client.put(
        f"/api/questions/{q_id}",
        headers=admin_headers,
        json={"title": "¿Cómo cambiar mi contraseña?", "keywords": "password, login"},
    )
    assert upd_resp.status_code == 200
    assert upd_resp.get_json()["data"]["question"]["keywords_list"] == ["password", "login"]

    del_resp = client.delete(f"/api/questions/{q_id}", headers=admin_headers)
    assert del_resp.status_code == 200
    assert del_resp.get_json()["data"]["question"]["is_active"] is False
    assert db.session.get(Question, q_id).is_active is False


def test_alternative_questions_crud_and_validations(client, admin_headers):
    """Gestión completa de preguntas alternativas vinculadas a una FAQ."""
    cat = _create_category(client, admin_headers, name="Cuentas")
    q_resp = client.post(
        "/api/questions",
        headers=admin_headers,
        json={"category_id": cat["id"], "title": "¿Cómo actualizar mi correo?"},
    )
    q_id = q_resp.get_json()["data"]["question"]["id"]

    alt1 = client.post(
        f"/api/questions/{q_id}/alternatives",
        headers=admin_headers,
        json={"text": "Quiero cambiar el email de mi cuenta"},
    )
    assert alt1.status_code == 201
    alt1_id = alt1.get_json()["data"]["alternative"]["id"]

    # No permite duplicar alternativa ni igualarla al título principal
    assert (
        client.post(
            f"/api/questions/{q_id}/alternatives",
            headers=admin_headers,
            json={"text": "quiero cambiar el email de mi cuenta"},
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"/api/questions/{q_id}/alternatives",
            headers=admin_headers,
            json={"text": "¿cómo actualizar mi correo?"},
        ).status_code
        == 409
    )

    # Listar y editar alternativa
    list_resp = client.get(f"/api/questions/{q_id}/alternatives", headers=admin_headers)
    assert list_resp.status_code == 200
    assert list_resp.get_json()["data"]["total"] == 1

    upd_resp = client.put(
        f"/api/alternatives/{alt1_id}",
        headers=admin_headers,
        json={"text": "¿Dónde modifico mi dirección de correo?"},
    )
    assert upd_resp.status_code == 200
    assert (
        upd_resp.get_json()["data"]["alternative"]["text"]
        == "¿Dónde modifico mi dirección de correo?"
    )

    # Detalle de la pregunta incluye alternativas
    detail_resp = client.get(f"/api/questions/{q_id}", headers=admin_headers)
    assert detail_resp.status_code == 200
    assert len(detail_resp.get_json()["data"]["question"]["alternatives"]) == 1

    # Eliminar alternativa
    del_resp = client.delete(f"/api/alternatives/{alt1_id}", headers=admin_headers)
    assert del_resp.status_code == 200
    assert db.session.get(AlternativeQuestion, alt1_id) is None
    assert client.delete(f"/api/alternatives/{alt1_id}", headers=admin_headers).status_code == 404


def test_answers_crud_primary_switching_and_validations(client, admin_headers):
    """CRUD de respuestas, unicidad de is_primary y desactivación lógica."""
    cat = _create_category(client, admin_headers, name="Horarios")
    q_resp = client.post(
        "/api/questions",
        headers=admin_headers,
        json={"category_id": cat["id"], "title": "¿Cuál es el horario de atención?"},
    )
    q_id = q_resp.get_json()["data"]["question"]["id"]

    # Crear respuesta principal desde /api/questions/<id>/answers
    a1_resp = client.post(
        f"/api/questions/{q_id}/answers",
        headers=admin_headers,
        json={
            "content": "Atendemos de lunes a viernes de 8:00 a 18:00.\nSábados medio día.",
            "is_primary": True,
        },
    )
    assert a1_resp.status_code == 201
    a1_id = a1_resp.get_json()["data"]["answer"]["id"]
    assert "\n" in a1_resp.get_json()["data"]["answer"]["content"]

    # Crear segunda respuesta como principal desde /api/answers -> reemplaza is_primary de la primera
    a2_resp = client.post(
        "/api/answers",
        headers=admin_headers,
        json={
            "question_id": q_id,
            "content": "Horario continuo de lunes a viernes de 8:00 a. m. a 6:00 p. m.",
            "is_primary": True,
        },
    )
    assert a2_resp.status_code == 201
    a2_id = a2_resp.get_json()["data"]["answer"]["id"]

    db.session.expire_all()
    assert db.session.get(Answer, a1_id).is_primary is False
    assert db.session.get(Answer, a2_id).is_primary is True

    # Validaciones: respuesta inactiva no puede ser principal
    bad_primary = client.post(
        "/api/answers",
        headers=admin_headers,
        json={
            "question_id": q_id,
            "content": "Borrador inactivo",
            "is_primary": True,
            "is_active": False,
        },
    )
    assert bad_primary.status_code == 400

    # Consultar detalle y filtrar por pregunta
    assert client.get(f"/api/answers/{a2_id}", headers=admin_headers).status_code == 200
    list_by_q = client.get(f"/api/answers?question_id={q_id}", headers=admin_headers)
    assert list_by_q.status_code == 200
    assert list_by_q.get_json()["data"]["total"] == 2

    # Actualizar primera respuesta para volverla principal y luego desactivar
    upd_a1 = client.put(
        f"/api/answers/{a1_id}",
        headers=admin_headers,
        json={"is_primary": True},
    )
    assert upd_a1.status_code == 200
    db.session.expire_all()
    assert db.session.get(Answer, a1_id).is_primary is True
    assert db.session.get(Answer, a2_id).is_primary is False

    del_a1 = client.delete(f"/api/answers/{a1_id}", headers=admin_headers)
    assert del_a1.status_code == 200
    del_data = del_a1.get_json()["data"]["answer"]
    assert del_data["is_active"] is False
    assert del_data["is_primary"] is False

    # 404 para IDs inexistentes
    assert client.get("/api/answers/99999", headers=admin_headers).status_code == 404
    assert client.get("/api/questions/99999/answers", headers=admin_headers).status_code == 404
    assert (
        client.post(
            "/api/answers",
            headers=admin_headers,
            json={"question_id": 99999, "content": "Sin pregunta"},
        ).status_code
        == 404
    )


def test_frontend_knowledge_page_and_assets_load(client):
    """Verifica que la vista HTML y scripts de Base de Conocimiento carguen."""
    page = client.get("/pages/knowledge.html")
    assert page.status_code == 200
    assert b"HelpDesk AI" in page.data

    assert client.get("/assets/js/knowledge.js").status_code == 200
    assert client.get("/assets/js/navbar.js").status_code == 200
