"""Utilidades transversales para HelpDesk AI."""

from .auth import auth_required, get_current_user, register_jwt_handlers, roles_required
from .errors import APIError, register_error_handlers
from .responses import error_response, success_response
from .validators import (
    get_json_body,
    parse_active_filter,
    validate_boolean,
    validate_category_name,
    validate_email,
    validate_full_name,
    validate_keywords,
    validate_optional_text,
    validate_password,
    validate_positive_int,
    validate_required_text,
    validate_role,
)

__all__ = [
    "APIError",
    "auth_required",
    "error_response",
    "get_current_user",
    "get_json_body",
    "parse_active_filter",
    "register_error_handlers",
    "register_jwt_handlers",
    "roles_required",
    "success_response",
    "validate_boolean",
    "validate_category_name",
    "validate_email",
    "validate_full_name",
    "validate_keywords",
    "validate_optional_text",
    "validate_password",
    "validate_positive_int",
    "validate_required_text",
    "validate_role",
]
