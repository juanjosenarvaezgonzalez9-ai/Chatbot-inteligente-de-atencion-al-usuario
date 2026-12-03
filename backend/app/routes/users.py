"""Rutas REST administrativas para el CRUD de usuarios y roles."""

from flask import Blueprint, request

from app.models import ROLE_ADMIN
from app.services import (
    create_user,
    deactivate_user,
    get_user_by_id,
    list_users,
    update_user,
)
from app.utils import get_current_user, get_json_body, roles_required, success_response

users_bp = Blueprint("users", __name__, url_prefix="/api/users")


@users_bp.get("")
@roles_required(ROLE_ADMIN)
def get_users():
    """Lista los usuarios registrados con filtros opcionales."""
    role = request.args.get("role")
    is_active = request.args.get("is_active")
    search = request.args.get("search")

    users = list_users(role=role, is_active=is_active, search=search)
    return success_response(
        data={"users": users, "total": len(users)},
        message="Listado de usuarios obtenido.",
    )


@users_bp.post("")
@roles_required(ROLE_ADMIN)
def create_user_route():
    """Crea un nuevo usuario con rol definido por el administrador."""
    data = get_json_body()
    user = create_user(data)
    return success_response(
        data={"user": user.to_dict()},
        message="Usuario creado correctamente.",
        status_code=201,
    )


@users_bp.get("/<int:user_id>")
@roles_required(ROLE_ADMIN)
def get_user_route(user_id: int):
    """Obtiene el detalle de un usuario específico."""
    user = get_user_by_id(user_id)
    return success_response(
        data={"user": user.to_dict()},
        message="Usuario encontrado.",
    )


@users_bp.put("/<int:user_id>")
@roles_required(ROLE_ADMIN)
def update_user_route(user_id: int):
    """Actualiza datos, rol o estado de un usuario."""
    data = get_json_body()
    acting_user = get_current_user()
    user = update_user(user_id=user_id, data=data, acting_user_id=acting_user.id)
    return success_response(
        data={"user": user.to_dict()},
        message="Usuario actualizado correctamente.",
    )


@users_bp.delete("/<int:user_id>")
@roles_required(ROLE_ADMIN)
def deactivate_user_route(user_id: int):
    """Desactiva lógicamente una cuenta de usuario."""
    acting_user = get_current_user()
    user = deactivate_user(user_id=user_id, acting_user_id=acting_user.id)
    return success_response(
        data={"user": user.to_dict()},
        message="Usuario desactivado correctamente.",
    )
