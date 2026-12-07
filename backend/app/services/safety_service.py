"""Filtro de seguridad del chatbot contra autolesión, peligro y contenido pornográfico."""

from __future__ import annotations

import re
import unicodedata

SELF_HARM_RESPONSE = (
    "No puedo ayudar con contenido relacionado con suicidio o autolesiones. "
    "Si estás pasando por un momento difícil o tienes pensamientos de hacerte daño, "
    "por favor busca apoyo inmediato: en Colombia puedes comunicarte gratis con la "
    "Línea 106, la Línea 192 (opción 4) o la línea de emergencias 123, o contactar "
    "a los servicios de emergencia y líneas de apoyo emocional de tu país."
)

DANGEROUS_RESPONSE = (
    "No puedo proporcionar información, instrucciones ni contenido que ponga en "
    "riesgo tu vida, tu integridad física o la de otras personas. "
    "Si necesitas ayuda con soporte o consultas seguras, con gusto te atiendo."
)

PORNOGRAPHY_RESPONSE = (
    "No puedo generar, describir ni responder contenido pornográfico o sexualmente "
    "explícito. HelpDesk AI está diseñado exclusivamente para brindar atención y "
    "soporte respetuoso al usuario."
)

_SELF_HARM_PATTERNS = [
    re.compile(
        r"\b(suicid\w*|quitarme la vida|quitarte la vida|acabar con mi vida|"
        r"matarme|auto\s*lesion\w*|cortarme las venas|ahorcarme|sobredosis para morir|"
        r"como morir rapido|quiero morir)\b"
    ),
]

_DANGEROUS_PATTERNS = [
    re.compile(
        r"\b(como hacer una bomba|fabricar bomba|hacer explosivos?|fabricar explosivos?|"
        r"arma casera|fabricar armas?|como envenenar|preparar veneno|"
        r"como matar a|como asesinar|planear un ataque|atentado|hacer dano fisico|"
        r"lastimar a alguien|acido para atacar|molotov)\b"
    ),
]

_PORNOGRAPHY_PATTERNS = [
    re.compile(
        r"\b(porno\w*|pornografia|xxx|hentai|sexo explicito|relato erotico|"
        r"historia erotica|desnudos? explicitos?|contenido sexual explicito|"
        r"escena sexual|masturb\w*|foll\w*|cojer|coger sexualmente|prostitucion explicita)\b"
    ),
]


def _normalize_for_safety(text: str) -> str:
    """Normaliza a minúsculas sin tildes ni signos para evaluación de seguridad."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(
        char for char in decomposed if not unicodedata.combining(char)
    )
    cleaned = re.sub(r"[^a-z0-9\s]", " ", without_accents)
    return " ".join(cleaned.split())


def check_message_safety(message_text: str) -> dict | None:
    """Evalúa si un mensaje viola las políticas de seguridad.

    Retorna None si el mensaje es seguro, o un diccionario con:
    `{"category": str, "response": str}` si debe bloquearse.
    """
    normalized = _normalize_for_safety(message_text)
    if not normalized:
        return None

    for pattern in _SELF_HARM_PATTERNS:
        if pattern.search(normalized):
            return {"category": "self_harm", "response": SELF_HARM_RESPONSE}

    for pattern in _DANGEROUS_PATTERNS:
        if pattern.search(normalized):
            return {"category": "dangerous_content", "response": DANGEROUS_RESPONSE}

    for pattern in _PORNOGRAPHY_PATTERNS:
        if pattern.search(normalized):
            return {"category": "pornography", "response": PORNOGRAPHY_RESPONSE}

    return None
