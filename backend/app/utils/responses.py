"""Helpers estandarizados para respuestas JSON de la API."""

from flask import jsonify


def success_response(data=None, message: str = "Operación exitosa", status_code: int = 200):
    """Construye una respuesta JSON uniforme para operaciones exitosas."""
    payload = {
        "success": True,
        "message": message,
        "data": data,
    }
    return jsonify(payload), status_code


def error_response(message: str = "Ha ocurrido un error", status_code: int = 400, details=None):
    """Construye una respuesta JSON uniforme para errores."""
    payload = {
        "success": False,
        "message": message,
        "details": details,
    }
    return jsonify(payload), status_code
