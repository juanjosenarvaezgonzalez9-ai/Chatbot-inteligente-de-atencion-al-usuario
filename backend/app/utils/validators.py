"""Validadores de entrada reutilizables para los endpoints de HelpDesk AI."""

import re

from flask import request

from app.models import VALID_ROLES
from app.utils.errors import APIError

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def get_json_body() -> dict:
    """Obtiene y valida que el cuerpo de la petición sea un objeto JSON."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise APIError("El cuerpo de la solicitud debe ser un objeto JSON válido.", status_code=400)
    return data


def validate_full_name(value) -> str:
    """Valida el nombre completo de un usuario (2 a 120 caracteres)."""
    if not isinstance(value, str):
        raise APIError("El nombre completo debe ser una cadena de texto.", status_code=400)

    cleaned = " ".join(value.strip().split())
    if len(cleaned) < 2 or len(cleaned) > 120:
        raise APIError(
            "El nombre completo debe tener entre 2 y 120 caracteres.",
            status_code=400,
        )
    return cleaned


def validate_email(value) -> str:
    """Valida y normaliza un correo electrónico."""
    if not isinstance(value, str):
        raise APIError("El correo electrónico debe ser una cadena de texto.", status_code=400)

    cleaned = value.strip().lower()
    if not cleaned or len(cleaned) > 150 or not EMAIL_REGEX.match(cleaned):
        raise APIError("El correo electrónico no tiene un formato válido.", status_code=400)
    return cleaned


def validate_password(value) -> str:
    """Valida requisitos mínimos de seguridad para una contraseña."""
    if not isinstance(value, str):
        raise APIError("La contraseña debe ser una cadena de texto.", status_code=400)

    if len(value) < 8 or len(value) > 128:
        raise APIError("La contraseña debe tener entre 8 y 128 caracteres.", status_code=400)

    has_letter = any(char.isalpha() for char in value)
    has_digit = any(char.isdigit() for char in value)
    if not (has_letter and has_digit):
        raise APIError(
            "La contraseña debe incluir al menos una letra y un número.",
            status_code=400,
        )
    return value


def validate_role(value) -> str:
    """Valida que el rol pertenezca a los roles permitidos del sistema."""
    if not isinstance(value, str):
        raise APIError("El rol debe ser una cadena de texto.", status_code=400)

    cleaned = value.strip().lower()
    if cleaned not in VALID_ROLES:
        allowed = ", ".join(sorted(VALID_ROLES))
        raise APIError(f"Rol inválido. Valores permitidos: {allowed}.", status_code=400)
    return cleaned


def validate_boolean(value, field_name: str) -> bool:
    """Valida que un campo sea estrictamente booleano."""
    if not isinstance(value, bool):
        raise APIError(f"El campo '{field_name}' debe ser booleano (true o false).", status_code=400)
    return value


def validate_category_name(value) -> str:
    """Valida el nombre de una categoría (2 a 100 caracteres)."""
    if not isinstance(value, str):
        raise APIError("El nombre de la categoría debe ser una cadena de texto.", status_code=400)

    cleaned = " ".join(value.strip().split())
    if len(cleaned) < 2 or len(cleaned) > 100:
        raise APIError(
            "El nombre de la categoría debe tener entre 2 y 100 caracteres.",
            status_code=400,
        )
    return cleaned


def validate_optional_text(value, field_name: str, max_length: int = 1000) -> str | None:
    """Valida un campo de texto opcional, retornando None si queda vacío."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise APIError(f"El campo '{field_name}' debe ser una cadena de texto.", status_code=400)

    cleaned = value.strip()
    if not cleaned:
        return None
    if len(cleaned) > max_length:
        raise APIError(
            f"El campo '{field_name}' no puede superar los {max_length} caracteres.",
            status_code=400,
        )
    return cleaned


def parse_active_filter(raw_value) -> bool | None:
    """Convierte el filtro booleano 'is_active' recibido por query string."""
    if raw_value is None or raw_value == "":
        return None
    if isinstance(raw_value, bool):
        return raw_value

    normalized = str(raw_value).strip().lower()
    if normalized == "true":
        return True
    if normalized == "false":
        return False

    raise APIError(
        "El filtro 'is_active' debe ser 'true' o 'false'.",
        status_code=400,
    )


def validate_positive_int(value, field_name: str) -> int:
    """Valida que el valor sea un entero positivo (rechazando booleanos)."""
    if isinstance(value, bool):
        raise APIError(f"El campo '{field_name}' debe ser un entero positivo.", status_code=400)

    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise APIError(
            f"El campo '{field_name}' debe ser un entero positivo.",
            status_code=400,
        ) from exc

    if parsed <= 0:
        raise APIError(f"El campo '{field_name}' debe ser mayor que cero.", status_code=400)
    return parsed


def validate_required_text(
    value,
    field_name: str,
    min_length: int = 3,
    max_length: int = 255,
    collapse_whitespace: bool = True,
) -> str:
    """Valida un texto obligatorio normalizando espacios."""
    if not isinstance(value, str):
        raise APIError(f"El campo '{field_name}' debe ser una cadena de texto.", status_code=400)

    cleaned = " ".join(value.strip().split()) if collapse_whitespace else value.strip()
    if len(cleaned) < min_length or len(cleaned) > max_length:
        raise APIError(
            f"El campo '{field_name}' debe tener entre {min_length} y {max_length} caracteres.",
            status_code=400,
        )
    return cleaned


def validate_keywords(value) -> str | None:
    """Normaliza palabras clave desde texto separado por comas o lista de strings."""
    if value is None:
        return None

    if isinstance(value, str):
        raw_items = value.split(",")
    elif isinstance(value, list):
        if not all(isinstance(item, str) for item in value):
            raise APIError(
                "Todas las palabras clave deben ser cadenas de texto.",
                status_code=400,
            )
        raw_items = value
    else:
        raise APIError(
            "El campo 'keywords' debe ser una cadena separada por comas o una lista.",
            status_code=400,
        )

    seen: set[str] = set()
    cleaned_items: list[str] = []
    for item in raw_items:
        token = " ".join(item.strip().split())
        if not token:
            continue
        lowered = token.lower()
        if lowered not in seen:
            seen.add(lowered)
            cleaned_items.append(token)

    if not cleaned_items:
        return None

    joined = ", ".join(cleaned_items)
    if len(joined) > 500:
        raise APIError(
            "Las palabras clave no pueden superar los 500 caracteres en total.",
            status_code=400,
        )
    return joined
