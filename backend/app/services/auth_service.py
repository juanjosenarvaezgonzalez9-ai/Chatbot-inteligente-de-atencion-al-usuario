"""Servicios de autenticación (registro e inicio de sesión con JWT)."""

from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import ROLE_USER, User
from app.utils.errors import APIError
from app.utils.validators import validate_email, validate_full_name, validate_password


def _build_auth_payload(user: User) -> dict:
    """Genera el token JWT y la carga serializada de sesión para un usuario."""
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role},
    )
    return {
        "access_token": access_token,
        "user": user.to_dict(),
    }


def register_user(data: dict) -> dict:
    """Registra un nuevo usuario estándar en SQLite y retorna su token JWT."""
    full_name = validate_full_name(data.get("full_name"))
    email = validate_email(data.get("email"))
    password = validate_password(data.get("password"))

    existing_user = db.session.scalar(db.select(User).where(User.email == email))
    if existing_user is not None:
        raise APIError(
            "Ya existe una cuenta registrada con ese correo electrónico.",
            status_code=409,
        )

    user = User(
        full_name=full_name,
        email=email,
        role=ROLE_USER,
        is_active=True,
    )
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return _build_auth_payload(user)


def login_user(data: dict) -> dict:
    """Autentica a un usuario mediante correo y contraseña y emite un JWT."""
    email = validate_email(data.get("email"))
    password = data.get("password")
    if not isinstance(password, str) or not password:
        raise APIError("Debes ingresar tu contraseña.", status_code=400)

    user = db.session.scalar(db.select(User).where(User.email == email))
    if user is None or not user.check_password(password):
        raise APIError("Credenciales inválidas.", status_code=401)

    if not user.is_active:
        raise APIError(
            "Tu cuenta se encuentra desactivada. Contacta al administrador.",
            status_code=403,
        )

    return _build_auth_payload(user)
