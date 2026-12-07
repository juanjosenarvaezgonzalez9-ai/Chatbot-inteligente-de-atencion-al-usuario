"""Pruebas funcionales, de regresión, usabilidad y despliegue WSGI para el MVP."""

import re
from pathlib import Path

from seed_demo import seed_demo_knowledge_base

from app import create_app
from app.extensions import db
from app.models import AlternativeQuestion, Answer, Category, Question

ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT_DIR / "frontend"


def test_seed_demo_knowledge_base_is_idempotent_and_powers_chatbot(
    client, admin_user, user_headers
):
    """seed_demo_knowledge_base() es idempotente y habilita consultas reales."""
    first_run = seed_demo_knowledge_base(admin_email=admin_user.email)
    assert first_run == {
        "categories_created": 4,
        "questions_created": 8,
        "alternatives_created": 16,
        "answers_created": 8,
    }

    second_run = seed_demo_knowledge_base(admin_email=admin_user.email)
    assert second_run == {
        "categories_created": 0,
        "questions_created": 0,
        "alternatives_created": 0,
        "answers_created": 0,
    }

    assert db.session.query(Category).count() == 4
    assert db.session.query(Question).count() == 8
    assert db.session.query(AlternativeQuestion).count() == 16
    assert db.session.query(Answer).count() == 8

    # Pruebas funcionales con consultas variadas en español
    queries = [
        ("No recuerdo mi clave para ingresar al sistema", True),
        ("como puedo pagar con pse o tarjeta", True),
        ("a que hora atienden los agentes de mesa de ayuda", True),
        ("donde veo mis conversaciones cerradas", True),
        ("que navegadores recomiendan usar", True),
        ("menu de almuerzo restaurante universitario", False),
    ]
    for text, expected_match in queries:
        resp = client.post(
            "/api/chatbot/ask",
            headers=user_headers,
            json={"message": text},
        )
        assert resp.status_code == 200
        assert resp.get_json()["data"]["matched"] is expected_match


def test_update_question_in_deactivated_category_regression(client, admin_headers):
    """Permite editar título/keywords si su categoría se desactivó, pero bloquea moverla a otra inactiva."""
    cat_a = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "Categoría Temporal"},
    ).get_json()["data"]["category"]
    cat_b = client.post(
        "/api/categories",
        headers=admin_headers,
        json={"name": "Otra Inactiva", "is_active": False},
    ).get_json()["data"]["category"]

    q = client.post(
        "/api/questions",
        headers=admin_headers,
        json={
            "category_id": cat_a["id"],
            "title": "¿Cómo solicito soporte remoto?",
            "keywords": "remoto, soporte",
        },
    ).get_json()["data"]["question"]

    # Desactivar la categoría actual
    assert client.delete(f"/api/categories/{cat_a['id']}", headers=admin_headers).status_code == 200

    # Editar título manteniendo la misma categoría sigue funcionando
    same_cat_edit = client.put(
        f"/api/questions/{q['id']}",
        headers=admin_headers,
        json={
            "category_id": cat_a["id"],
            "title": "¿Cómo solicito asistencia técnica remota?",
        },
    )
    assert same_cat_edit.status_code == 200
    assert (
        same_cat_edit.get_json()["data"]["question"]["title"]
        == "¿Cómo solicito asistencia técnica remota?"
    )

    # Moverla hacia otra categoría inactiva debe seguir rechazándose (400)
    move_to_inactive = client.put(
        f"/api/questions/{q['id']}",
        headers=admin_headers,
        json={"category_id": cat_b["id"]},
    )
    assert move_to_inactive.status_code == 400


def test_frontend_usability_links_and_accessibility_basics(client):
    """Audita idioma español, responsive viewport, cero enlaces '#' y recursos válidos."""
    html_files = [
        FRONTEND_DIR / "index.html",
        *sorted((FRONTEND_DIR / "pages").glob("*.html")),
    ]
    assert len(html_files) == 7

    referenced_urls: set[str] = set()
    for html_path in html_files:
        content = html_path.read_text(encoding="utf-8")
        assert '<html lang="es">' in content, f"Falta lang='es' en {html_path.name}"
        assert 'name="viewport"' in content, f"Falta viewport en {html_path.name}"
        assert "<title>" in content and "HelpDesk AI" in content, f"Título inválido en {html_path.name}"
        assert "/assets/css/styles.css" in content, f"Falta styles.css en {html_path.name}"
        assert 'href="#"' not in content, f"Enlace muerto href='#' en {html_path.name}"

        for match in re.findall(r'(?:href|src)="(\/(?:pages|assets)\/[^"]+)"', content):
            referenced_urls.add(match)

    for url in sorted(referenced_urls):
        resp = client.get(url)
        assert resp.status_code == 200, f"Recurso referenciado roto: {url}"


def test_production_config_and_http_error_handling(client):
    """Verifica perfil production/WSGI sin DEBUG y respuesta JSON en error 405."""
    prod_app = create_app("production")
    assert prod_app.config["DEBUG"] is False
    assert prod_app.config["TESTING"] is False

    method_not_allowed = client.post("/api/health")
    assert method_not_allowed.status_code == 405
    payload = method_not_allowed.get_json()
    assert payload["success"] is False
    assert "permitido" in payload["message"].lower()
