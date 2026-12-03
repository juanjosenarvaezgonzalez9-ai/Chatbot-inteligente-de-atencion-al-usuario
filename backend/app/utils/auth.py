"""Utilidades de autenticación JWT y autorización por roles."""

from functools import wraps

from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models import User
from app.utils.errors import APIError
from app.utils.responses import error_response


def register_jwt_handlers(jwt_manager) -> None:
    """Configura respuestas JSON en español para errores de tokens JWT."""

    @jwt_manager.unauthorized_loader
    def handle_missing_token(reason: str):
        return error_response("Token de autenticación requerido.", status_code=401)

    @jwt_manager.invalid_token_loader
    def handle_invalid_token(reason: str):
        return error_response("Token de autenticación inválido.", status_code=401)

    @jwt_manager.expired_token_loader
    def handle_expired_token(jwt_header, jwt_payload):
        return error_response(
            "Tu sesión ha expirado. Inicia sesión nuevamente.",
            status_code=401,
        )

    @jwt_manager.revoked_token_loader
    def handle_revoked_token(jwt_header, jwt_payload):
        return error_response("Token de autenticación revocado.", status_code=401)


def get_current_user() -> User:
    """Obtiene el usuario autenticado actual y verifica que permanezca activo."""
    identity = get_jwt_identity()
    try:
        user_id = int(identity)
    except (TypeError, ValueError) as exc:
        raise APIError("Identidad de token inválida.", status_code=401) from exc

    user = db.session.get(User, user_id)
    if user is None or not user.is_active:
        raise APIError("Usuario inactivo o no encontrado.", status_code=401)
    return user


def auth_required():
    """Decorador que exige un JWT válido y un usuario activo en la base de datos."""

    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            get_current_user()
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def roles_required(*allowed_roles: str):
    """Decorador que restringe el acceso a los roles especificados."""

    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if user.role not in allowed_roles:
                raise APIError(
                    "No tienes permisos para realizar esta acción.",
                    status_code=403,
                )
            return fn(*args, **kwargs)

        return wrapper

    return decorator
