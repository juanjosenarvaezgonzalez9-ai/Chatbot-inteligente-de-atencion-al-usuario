"""Servicios de negocio para el CRUD de categorías de la base de conocimiento."""

from sqlalchemy import func, or_

from app.extensions import db
from app.models import Category
from app.utils.errors import APIError
from app.utils.validators import (
    parse_active_filter,
    validate_boolean,
    validate_category_name,
    validate_optional_text,
)


def _ensure_unique_category_name(
    name: str,
    exclude_category_id: int | None = None,
) -> None:
    """Verifica unicidad de nombre de categoría sin distinguir mayúsculas."""
    query = db.select(Category).where(func.lower(Category.name) == name.lower())
    if exclude_category_id is not None:
        query = query.where(Category.id != exclude_category_id)

    if db.session.scalar(query) is not None:
        raise APIError(
            "Ya existe una categoría registrada con ese nombre.",
            status_code=409,
        )


def list_categories(is_active=None, search: str | None = None) -> list[dict]:
    """Lista categorías ordenadas alfabéticamente con filtros opcionales."""
    stmt = db.select(Category).order_by(Category.name.asc())

    parsed_active = parse_active_filter(is_active)
    if parsed_active is not None:
        stmt = stmt.where(Category.is_active.is_(parsed_active))

    if search is not None and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Category.name.ilike(pattern),
                Category.description.ilike(pattern),
            )
        )

    categories = db.session.scalars(stmt).all()
    return [category.to_dict() for category in categories]


def get_category_by_id(category_id: int) -> Category:
    """Obtiene una categoría por su ID o lanza 404 si no existe."""
    category = db.session.get(Category, category_id)
    if category is None:
        raise APIError("Categoría no encontrada.", status_code=404)
    return category


def create_category(data: dict) -> Category:
    """Crea una nueva categoría en SQLite."""
    name = validate_category_name(data.get("name"))
    description = validate_optional_text(data.get("description"), "description")
    is_active = validate_boolean(data.get("is_active", True), "is_active")

    _ensure_unique_category_name(name)

    category = Category(
        name=name,
        description=description,
        is_active=is_active,
    )
    db.session.add(category)
    db.session.commit()
    return category


def update_category(category_id: int, data: dict) -> Category:
    """Actualiza nombre, descripción o estado activo de una categoría."""
    category = get_category_by_id(category_id)

    updatable_keys = {"name", "description", "is_active"}
    if not any(key in data for key in updatable_keys):
        raise APIError(
            "Debes enviar al menos un campo válido para actualizar.",
            status_code=400,
        )

    if "name" in data:
        new_name = validate_category_name(data.get("name"))
        _ensure_unique_category_name(new_name, exclude_category_id=category.id)
        category.name = new_name

    if "description" in data:
        category.description = validate_optional_text(
            data.get("description"),
            "description",
        )

    if "is_active" in data:
        category.is_active = validate_boolean(data.get("is_active"), "is_active")

    db.session.commit()
    return category


def deactivate_category(category_id: int) -> Category:
    """Desactiva lógicamente una categoría para conservar integridad histórica."""
    category = get_category_by_id(category_id)
    category.is_active = False
    db.session.commit()
    return category
