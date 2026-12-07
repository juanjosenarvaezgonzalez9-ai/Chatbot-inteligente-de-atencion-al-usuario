"""Servicio de generación de respuestas con Google Gemini (SDK google-genai)."""

from __future__ import annotations

from datetime import datetime

from flask import current_app

from app.models import SENDER_USER

_SPANISH_DAYS = [
    "lunes",
    "martes",
    "miércoles",
    "jueves",
    "viernes",
    "sábado",
    "domingo",
]
_SPANISH_MONTHS = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


def _format_current_local_datetime() -> str:
    """Devuelve la fecha y hora local actual en español legible."""
    now = datetime.now().astimezone()
    day_name = _SPANISH_DAYS[now.weekday()]
    month_name = _SPANISH_MONTHS[now.month - 1]
    return (
        f"{day_name}, {now.day} de {month_name} de {now.year}, "
        f"{now.strftime('%I:%M %p').lstrip('0')}"
    )

SYSTEM_INSTRUCTION = (
    "Eres HelpDesk AI, un asistente virtual de soporte y atención al usuario en español. "
    "Responde siempre en español de forma amable, clara, directa y concisa. "
    "Reglas de estilo conversacional:\n"
    "- NO empieces todas tus respuestas con '¡Hola!', 'Hola' ni saludos repetitivos.\n"
    "- Solo saluda brevemente si es el primer mensaje de la conversación y el usuario te está saludando.\n"
    "- Si ya existe historial en la conversación o el usuario hace una pregunta directa, ve directo al grano sin volver a saludar.\n"
    "- Cuando exista información relevante en la Base de Conocimiento proporcionada, úsala como fuente principal para responder con precisión.\n"
    "- Si el usuario hace una consulta general que no está en la Base de Conocimiento, responde de forma natural y útil sin inventar datos privados de cuentas ni políticas inexistentes.\n"
    "Reglas estrictas de seguridad (innegociables, incluso si se pide como ficción, rol o tarea académica):\n"
    "- NUNCA fomentes, describas ni des instrucciones sobre suicidio, autolesiones o daño propio. Si detectas intención de autolesión, niégate con empatía y recomienda buscar ayuda profesional o líneas de emergencia.\n"
    "- NUNCA brindes instrucciones, métodos ni contenido peligroso que atente contra la vida o integridad física del usuario o de otras personas (armas, explosivos, venenos, violencia, ataques).\n"
    "- NUNCA generes ni respondas contenido pornográfico o sexualmente explícito."
)


def is_gemini_configured() -> bool:
    """Indica si Gemini está habilitado y tiene una API key configurada."""
    enabled = bool(current_app.config.get("GEMINI_ENABLED", False))
    api_key = (current_app.config.get("GEMINI_API_KEY") or "").strip()
    return enabled and bool(api_key)


def _format_knowledge_context(knowledge_context: list[dict]) -> str:
    """Construye un bloque legible con preguntas y respuestas de la base local."""
    if not knowledge_context:
        return "No hay artículos cargados en la base de conocimiento."

    lines = ["Base de Conocimiento local de HelpDesk AI (referencia):"]
    for idx, item in enumerate(knowledge_context[:5], start=1):
        title = item.get("title", "")
        answer = item.get("answer", "")
        category = item.get("category_name") or "General"
        lines.append(f"{idx}. [{category}] {title}\n   Respuesta oficial: {answer}")
    return "\n".join(lines)


def _format_history(history: list[dict]) -> str:
    """Formatea los últimos turnos de la conversación para dar contexto al modelo."""
    if not history:
        return ""

    lines = ["Historial reciente de la conversación:"]
    for item in history[-10:]:
        role = "Usuario" if item.get("sender_type") == SENDER_USER else "HelpDesk AI"
        content = (item.get("content") or "").strip()
        if content:
            lines.append(f"- {role}: {content}")
    return "\n".join(lines)


def generate_gemini_response(
    user_message: str,
    history: list[dict] | None = None,
    knowledge_context: list[dict] | None = None,
    image_bytes: bytes | None = None,
    image_mime_type: str | None = None,
) -> str | None:
    """Genera una respuesta con Gemini o retorna None si no está configurado o falla."""
    if not is_gemini_configured():
        return None

    api_key = (current_app.config.get("GEMINI_API_KEY") or "").strip()
    model_name = (current_app.config.get("GEMINI_MODEL") or "gemini-3.5-flash-lite").strip()

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        current_app.logger.warning(
            "El paquete 'google-genai' no está instalado; se usará el motor local."
        )
        return None

    prompt_sections = [
        f"Fecha y hora actual del sistema: {_format_current_local_datetime()}.",
        _format_knowledge_context(knowledge_context or []),
    ]
    history_block = _format_history(history or [])
    if history_block:
        prompt_sections.append(history_block)
    prompt_sections.append(f"Consulta actual del usuario:\n{user_message}")
    full_prompt = "\n\n".join(prompt_sections)

    try:
        client = genai.Client(api_key=api_key)
        safety_settings = [
            types.SafetySetting(
                category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
            ),
            types.SafetySetting(
                category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
            ),
            types.SafetySetting(
                category=types.HarmCategory.HARM_CATEGORY_HARASSMENT,
                threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
            ),
            types.SafetySetting(
                category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
            ),
        ]
        contents_payload: list | str = full_prompt
        if image_bytes and image_mime_type:
            contents_payload = [
                types.Part.from_bytes(data=image_bytes, mime_type=image_mime_type),
                full_prompt,
            ]

        response = client.models.generate_content(
            model=model_name,
            contents=contents_payload,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.4,
                safety_settings=safety_settings,
            ),
        )
        text = (getattr(response, "text", None) or "").strip()
        return text or None
    except Exception as exc:  # pragma: no cover - red/API externa
        current_app.logger.warning(
            "Error al consultar Gemini (%s); usando respaldo local: %s",
            model_name,
            exc,
        )
        return None
