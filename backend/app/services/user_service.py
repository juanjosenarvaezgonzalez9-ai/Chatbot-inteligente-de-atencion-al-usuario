"""Servicios de negocio para el CRUD de usuarios y gestión de roles."""

from sqlalchemy import or_

from app.extensions import db
from app.models import ROLE_ADMIN, ROLE_USER, User
from app.utils.errors import APIError
from app.utils.validators import (
    parse_active_filter,
    validate_boolean,
    validate_email,
    validate_full_name,
    validate_password,
    validate_role,
)


def _ensure_unique_email(email: str, exclude_user_id: int | None = None) -> None:
    """Verifica que el correo electrónico no pertenezca a otro usuario."""
    query = db.select(User).where(User.email == email)
    if exclude_user_id is not None:
        query = query.where(User.id != exclude_user_id)

    if db.session.scalar(query) is not None:
        raise APIError(
            "Ya existe otro usuario registrado con ese correo electrónico.",
            status_code=409,
        )


def list_users(
    role: str | None = None,
    is_active=None,
    search: str | None = None,
) -> list[dict]:
    """Lista usuarios aplicando filtros opcionales por rol, estado o texto."""
    stmt = db.select(User).order_by(User.id.asc())

    if role is not None and role.strip():
        validated_role = validate_role(role)
        stmt = stmt.where(User.role == validated_role)

    parsed_active = parse_active_filter(is_active)
    if parsed_active is not None:
        stmt = stmt.where(User.is_active.is_(parsed_active))

    if search is not None and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                User.full_name.ilike(pattern),
                User.email.ilike(pattern),
            )
        )

    users = db.session.scalars(stmt).all()
    return [user.to_dict() for user in users]


def get_user_by_id(user_id: int) -> User:
    """Obtiene un usuario por su ID o lanza 404 si no existe."""
    user = db.session.get(User, user_id)
    if user is None:
        raise APIError("Usuario no encontrado.", status_code=404)
    return user


def create_user(data: dict) -> User:
    """Crea un nuevo usuario desde el módulo administrativo."""
    full_name = validate_full_name(data.get("full_name"))
    email = validate_email(data.get("email"))
    password = validate_password(data.get("password"))

    raw_role = data.get("role", ROLE_USER)
    role = validate_role(raw_role)

    raw_is_active = data.get("is_active", True)
    is_active = validate_boolean(raw_is_active, "is_active")

    _ensure_unique_email(email)

    user = User(
        full_name=full_name,
        email=email,
        role=role,
        is_active=is_active,
    )
    user.set_password(password)

    db.session.add(user)
    db.session.commit()
    return user


def update_user(user_id: int, data: dict, acting_user_id: int) -> User:
    """Actualiza datos, rol o estado de un usuario existente."""
    user = get_user_by_id(user_id)

    updatable_keys = {"full_name", "email", "password", "role", "is_active"}
    if not any(key in data for key in updatable_keys):
        raise APIError(
            "Debes enviar al menos un campo válido para actualizar.",
            status_code=400,
        )

    if "full_name" in data:
        user.full_name = validate_full_name(data.get("full_name"))

    if "email" in data:
        new_email = validate_email(data.get("email"))
        _ensure_unique_email(new_email, exclude_user_id=user.id)
        user.email = new_email

    if "password" in data and data.get("password") not in (None, ""):
        user.set_password(validate_password(data.get("password")))

    if "role" in data:
        new_role = validate_role(data.get("role"))
        if user.id == acting_user_id and new_role != ROLE_ADMIN:
            raise APIError(
                "No puedes retirar tu propio rol de administrador.",
                status_code=400,
            )
        user.role = new_role

    if "is_active" in data:
        new_active = validate_boolean(data.get("is_active"), "is_active")
        if user.id == acting_user_id and not new_active:
            raise APIError(
                "No puedes desactivar tu propia cuenta mientras tienes sesión activa.",
                status_code=400,
            )
        user.is_active = new_active

    db.session.commit()
    return user


def deactivate_user(user_id: int, acting_user_id: int) -> User:
    """Desactiva lógicamente una cuenta de usuario sin eliminar historial."""
    user = get_user_by_id(user_id)

    if user.id == acting_user_id:
        raise APIError(
            "No puedes desactivar tu propia cuenta mientras tienes sesión activa.",
            status_code=400,
        )

    user.is_active = False
    db.session.commit()
    return user
