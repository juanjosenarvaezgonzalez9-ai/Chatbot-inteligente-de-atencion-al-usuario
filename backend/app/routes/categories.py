"""Rutas REST para la gestión de categorías de la base de conocimiento."""

from flask import Blueprint, request

from app.models import ROLE_ADMIN
from app.services import (
    create_category,
    deactivate_category,
    get_category_by_id,
    list_categories,
    update_category,
)
from app.utils import auth_required, get_json_body, roles_required, success_response

categories_bp = Blueprint("categories", __name__, url_prefix="/api/categories")


@categories_bp.get("")
@auth_required()
def get_categories():
    """Lista categorías registradas con filtros opcionales por estado o texto."""
    is_active = request.args.get("is_active")
    search = request.args.get("search")

    categories = list_categories(is_active=is_active, search=search)
    return success_response(
        data={"categories": categories, "total": len(categories)},
        message="Listado de categorías obtenido.",
    )


@categories_bp.get("/<int:category_id>")
@auth_required()
def get_category_route(category_id: int):
    """Obtiene el detalle de una categoría por su ID."""
    category = get_category_by_id(category_id)
    return success_response(
        data={"category": category.to_dict()},
        message="Categoría encontrada.",
    )


@categories_bp.post("")
@roles_required(ROLE_ADMIN)
def create_category_route():
    """Crea una nueva categoría (solo administradores)."""
    data = get_json_body()
    category = create_category(data)
    return success_response(
        data={"category": category.to_dict()},
        message="Categoría creada correctamente.",
        status_code=201,
    )


@categories_bp.put("/<int:category_id>")
@roles_required(ROLE_ADMIN)
def update_category_route(category_id: int):
    """Actualiza una categoría existente (solo administradores)."""
    data = get_json_body()
    category = update_category(category_id=category_id, data=data)
    return success_response(
        data={"category": category.to_dict()},
        message="Categoría actualizada correctamente.",
    )


@categories_bp.delete("/<int:category_id>")
@roles_required(ROLE_ADMIN)
def deactivate_category_route(category_id: int):
    """Desactiva lógicamente una categoría (solo administradores)."""
    category = deactivate_category(category_id=category_id)
    return success_response(
        data={"category": category.to_dict()},
        message="Categoría desactivada correctamente.",
    )
