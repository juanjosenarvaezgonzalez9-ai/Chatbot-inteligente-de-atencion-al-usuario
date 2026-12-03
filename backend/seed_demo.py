"""Script idempotente para poblar la base de conocimiento de demostración en SQLite."""

import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import func

BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(ROOT_DIR / ".env")

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import (  # noqa: E402
    AlternativeQuestion,
    Answer,
    Category,
    Question,
    User,
)

DEMO_CATALOG = [
    {
        "name": "Accesos y Cuentas",
        "description": "Consultas sobre inicio de sesión, contraseñas y gestión de perfil.",
        "questions": [
            {
                "title": "¿Cómo restablecer mi contraseña olvidada?",
                "keywords": "contraseña, clave, recuperar acceso, olvido",
                "alternatives": [
                    "No recuerdo mi clave para ingresar al sistema",
                    "Olvidé mi contraseña y necesito recuperarla",
                ],
                "answer": (
                    "1. Dirígete a la pantalla de acceso en HelpDesk AI.\n"
                    "2. Selecciona la opción de recuperación o contacta al administrador de tu cuenta.\n"
                    "3. Si ya tienes sesión abierta, solicita al administrador la actualización desde el panel de Usuarios."
                ),
            },
            {
                "title": "¿Cómo crear una cuenta nueva de usuario?",
                "keywords": "registro, crear cuenta, nuevo usuario, inscripción",
                "alternatives": [
                    "Quiero registrarme por primera vez en la plataforma",
                    "¿Dónde me registro para usar el chatbot?",
                ],
                "answer": (
                    "Ingresa a /pages/auth.html, selecciona la pestaña 'Registrarse', "
                    "completa tu nombre completo, correo electrónico y una contraseña de al menos 8 caracteres con letras y números."
                ),
            },
        ],
    },
    {
        "name": "Soporte Técnico",
        "description": "Orientación ante fallos de red, errores del navegador y funcionamiento del sistema.",
        "questions": [
            {
                "title": "¿Qué hago si la página no carga o muestra error de conexión?",
                "keywords": "error conexión, servidor caído, página no carga, red",
                "alternatives": [
                    "No puedo conectarme al servidor de la aplicación",
                    "La plataforma muestra error de red al enviar mensajes",
                ],
                "answer": (
                    "Verifica primero el botón 'Verificar conexión con el servidor' en la página de inicio. "
                    "Si el error persiste, limpia la caché del navegador, revisa tu conexión a internet o reporta el código de error al soporte técnico."
                ),
            },
            {
                "title": "¿Qué navegadores son compatibles con HelpDesk AI?",
                "keywords": "navegador, chrome, edge, firefox, compatibilidad",
                "alternatives": [
                    "¿Puedo usar la plataforma desde el celular o Edge?",
                    "Navegadores recomendados para abrir la aplicación",
                ],
                "answer": (
                    "HelpDesk AI es compatible con versiones recientes de Google Chrome, Microsoft Edge, "
                    "Mozilla Firefox y Safari tanto en escritorio como en dispositivos móviles."
                ),
            },
        ],
    },
    {
        "name": "Facturación y Pagos",
        "description": "Dudas sobre comprobantes, recibos y métodos de pago.",
        "questions": [
            {
                "title": "¿Dónde descargo mi factura o comprobante en PDF?",
                "keywords": "factura, pdf, recibo, comprobante, descarga",
                "alternatives": [
                    "Necesito bajar el soporte de pago del mes",
                    "¿Cómo obtengo copia de mi factura electrónica?",
                ],
                "answer": (
                    "Puedes consultar tus comprobantes en el portal de pagos asociado a tu cuenta. "
                    "Si necesitas reexpedición o corrección de datos tributarios, solicita asistencia indicando tu número de referencia."
                ),
            },
            {
                "title": "¿Qué medios de pago están habilitados?",
                "keywords": "medios de pago, tarjeta, transferencia, pse, pagar",
                "alternatives": [
                    "¿Puedo pagar con tarjeta débito o transferencia bancaria?",
                    "Formas de pago aceptadas por el servicio",
                ],
                "answer": (
                    "Aceptamos pagos con tarjeta débito/crédito, transferencia bancaria y pagos electrónicos PSE "
                    "a través de la pasarela autorizada."
                ),
            },
        ],
    },
    {
        "name": "Horarios y Atención",
        "description": "Información sobre horarios de servicio, canales de contacto y seguimiento.",
        "questions": [
            {
                "title": "¿Cuál es el horario de atención del equipo de soporte?",
                "keywords": "horario, atención, soporte humano, días, horas",
                "alternatives": [
                    "¿A qué hora atienden los agentes de mesa de ayuda?",
                    "¿Tienen atención los fines de semana?",
                ],
                "answer": (
                    "El chatbot local atiende las 24 horas del día. "
                    "El equipo de soporte humano atiende de lunes a viernes de 8:00 a. m. a 6:00 p. m. y sábados de 8:00 a. m. a 12:00 m."
                ),
            },
            {
                "title": "¿Cómo consulto el historial de mis conversaciones anteriores?",
                "keywords": "historial, conversaciones, mensajes anteriores, seguimiento",
                "alternatives": [
                    "¿Dónde veo las preguntas que hice ayer?",
                    "Quiero revisar una conversación cerrada",
                ],
                "answer": (
                    "Ingresa a la sección 'Chatbot' en el menú superior. "
                    "En el panel izquierdo 'Historial de Conversaciones' puedes filtrar entre abiertas o cerradas y abrir cualquiera para revisar sus mensajes."
                ),
            },
        ],
    },
]


def seed_demo_knowledge_base(admin_email: str | None = None) -> dict:
    """Inserta categorías, preguntas, alternativas y respuestas de demo sin duplicar."""
    created_by = None
    if admin_email:
        admin_user = db.session.scalar(
            db.select(User).where(func.lower(User.email) == admin_email.strip().lower())
        )
        if admin_user is not None:
            created_by = admin_user.id

    stats = {
        "categories_created": 0,
        "questions_created": 0,
        "alternatives_created": 0,
        "answers_created": 0,
    }

    for cat_spec in DEMO_CATALOG:
        category = db.session.scalar(
            db.select(Category).where(func.lower(Category.name) == cat_spec["name"].lower())
        )
        if category is None:
            category = Category(
                name=cat_spec["name"],
                description=cat_spec["description"],
                is_active=True,
            )
            db.session.add(category)
            db.session.flush()
            stats["categories_created"] += 1

        for q_spec in cat_spec["questions"]:
            question = db.session.scalar(
                db.select(Question).where(
                    Question.category_id == category.id,
                    func.lower(Question.title) == q_spec["title"].lower(),
                )
            )
            if question is None:
                question = Question(
                    category_id=category.id,
                    title=q_spec["title"],
                    keywords=q_spec["keywords"],
                    is_active=True,
                    created_by=created_by,
                )
                db.session.add(question)
                db.session.flush()
                stats["questions_created"] += 1

            for alt_text in q_spec["alternatives"]:
                existing_alt = db.session.scalar(
                    db.select(AlternativeQuestion).where(
                        AlternativeQuestion.question_id == question.id,
                        func.lower(AlternativeQuestion.text) == alt_text.lower(),
                    )
                )
                if existing_alt is None:
                    db.session.add(
                        AlternativeQuestion(question_id=question.id, text=alt_text)
                    )
                    stats["alternatives_created"] += 1

            has_any_answer = db.session.scalar(
                db.select(Answer).where(Answer.question_id == question.id)
            )
            if has_any_answer is None:
                db.session.add(
                    Answer(
                        question_id=question.id,
                        content=q_spec["answer"],
                        is_primary=True,
                        is_active=True,
                    )
                )
                stats["answers_created"] += 1

    db.session.commit()
    return stats


def parse_args() -> argparse.Namespace:
    """Procesa argumentos opcionales del script de datos semilla."""
    parser = argparse.ArgumentParser(
        description="Carga datos de demostración de la base de conocimiento en SQLite.",
    )
    parser.add_argument(
        "--admin-email",
        help="Correo de un administrador existente para asociarlo como creador (opcional).",
    )
    return parser.parse_args()


def main() -> int:
    """Ejecuta la carga idempotente de la base de conocimiento de demostración."""
    args = parse_args()
    app = create_app()
    with app.app_context():
        result = seed_demo_knowledge_base(admin_email=args.admin_email)
    print(
        "Carga de demostración completada: "
        f"{result['categories_created']} categorías, "
        f"{result['questions_created']} preguntas, "
        f"{result['alternatives_created']} alternativas y "
        f"{result['answers_created']} respuestas nuevas."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
