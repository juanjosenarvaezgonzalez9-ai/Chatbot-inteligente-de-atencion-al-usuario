"""Rutas REST de autenticación (registro, inicio de sesión y perfil actual)."""

from flask import Blueprint

from app.services import login_user, register_user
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
