"""Utilidades transversales para HelpDesk AI."""

from .errors import APIError, register_error_handlers
from .responses import error_response, success_response

__all__ = [
    "APIError",
    "error_response",
    "register_error_handlers",
    "success_response",
]
