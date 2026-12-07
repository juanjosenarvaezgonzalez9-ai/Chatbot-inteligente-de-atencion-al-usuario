"""Rutas REST de autenticación (registro, inicio de sesión y perfil actual)."""

from flask import Blueprint, request

from app.services import (
    login_user,
    register_user,
    request_password_reset,
    reset_password_with_token,
)
from app.utils import auth_required, get_current_user, get_json_body, success_response

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    """Registra una nueva cuenta de usuario estándar y retorna su JWT."""
    data = get_json_body()
    result = register_user(data)
    return success_response(
        data=result,
        message="Usuario registrado correctamente.",
        status_code=201,
    )


@auth_bp.post("/login")
def login():
    """Autentica un usuario existente y retorna su JWT."""
    data = get_json_body()
    result = login_user(data)
    return success_response(
        data=result,
        message="Inicio de sesión exitoso.",
    )


@auth_bp.get("/me")
@auth_required()
def me():
    """Retorna la información del usuario autenticado actualmente."""
    user = get_current_user()
    return success_response(
        data={"user": user.to_dict()},
        message="Perfil de usuario obtenido.",
    )


@auth_bp.post("/forgot-password")
def forgot_password():
    """Solicita un correo de recuperación de contraseña."""
    data = get_json_body()
    result = request_password_reset(data.get("email"), request.host_url)
    return success_response(
        data=result,
        message=result["message"],
    )


@auth_bp.post("/reset-password")
def reset_password():
    """Restablece la contraseña usando un token de recuperación válido."""
    data = get_json_body()
    result = reset_password_with_token(data)
    return success_response(
        data=result,
        message="Contraseña restablecida correctamente. Ya puedes iniciar sesión.",
    )
