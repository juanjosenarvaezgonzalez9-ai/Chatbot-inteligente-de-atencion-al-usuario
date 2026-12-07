"""Servicios de autenticación (registro, inicio de sesión y recuperación de contraseña con JWT)."""

from datetime import timedelta
from email.message import EmailMessage
import os
import smtplib

from flask import current_app
from flask_jwt_extended import create_access_token, decode_token

from app.extensions import db
from app.models import ROLE_USER, User
from app.utils.errors import APIError
from app.utils.validators import (
    validate_email,
    validate_full_name,
    validate_password,
    validate_required_text,
)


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


def _send_recovery_email(to_email: str, full_name: str, reset_link: str) -> str:
    """Envía el correo de recuperación por SMTP si está configurado; si no, usa vista local."""
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587") or "587")
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_password = os.getenv("SMTP_PASSWORD", "").strip()
    smtp_from = os.getenv("SMTP_FROM", smtp_user or "no-reply@helpdesk-ai.local").strip()

    if not (smtp_host and smtp_user and smtp_password):
        current_app.logger.info(
            "Recuperación de contraseña (modo local sin SMTP) para %s: %s",
            to_email,
            reset_link,
        )
        return "local_preview"

    msg = EmailMessage()
    msg["Subject"] = "Recuperación de contraseña — HelpDesk AI"
    msg["From"] = smtp_from
    msg["To"] = to_email
    msg.set_content(
        f"Hola {full_name},\n\n"
        "Recibimos una solicitud para restablecer tu contraseña en HelpDesk AI.\n"
        f"Abre el siguiente enlace (válido por 30 minutos):\n{reset_link}\n\n"
        "Si no solicitaste este cambio, puedes ignorar este mensaje.\n"
    )

    try:
        if smtp_port == 465:
            with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15) as server:
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
        return "smtp"
    except Exception as exc:
        current_app.logger.warning(
            "No se pudo enviar correo SMTP a %s (%s); usando enlace local.",
            to_email,
            exc,
        )
        return "local_preview"


def request_password_reset(email_raw: str, base_url: str) -> dict:
    """Genera un token de recuperación (30 min) y envía el correo correspondiente."""
    email = validate_email(email_raw)
    user = db.session.scalar(db.select(User).where(User.email == email))

    if user is None or not user.is_active:
        return {
            "sent": True,
            "delivery": "none",
            "message": (
                "Si el correo está registrado y activo, recibirás las instrucciones "
                "para restablecer tu contraseña."
            ),
        }

    reset_token = create_access_token(
        identity=str(user.id),
        additional_claims={"purpose": "password_reset"},
        expires_delta=timedelta(minutes=30),
    )
    clean_base = base_url.rstrip("/")
    reset_link = f"{clean_base}/pages/auth.html?reset_token={reset_token}"
    delivery = _send_recovery_email(user.email, user.full_name, reset_link)

    payload = {
        "sent": True,
        "delivery": delivery,
        "message": (
            f"Se envió un correo de recuperación a {user.email}."
            if delivery == "smtp"
            else "Enlace de recuperación generado (modo local sin servidor SMTP configurado)."
        ),
    }
    if delivery != "smtp":
        payload["reset_link"] = reset_link
        payload["reset_token"] = reset_token
    return payload


def reset_password_with_token(data: dict) -> dict:
    """Valida el token de recuperación y actualiza la contraseña en SQLite."""
    token = validate_required_text(data.get("token"), "token", min_length=10, max_length=2000)
    new_password = validate_password(data.get("new_password"))

    try:
        decoded = decode_token(token)
    except Exception as exc:
        raise APIError(
            "El enlace o token de recuperación es inválido o ha expirado.",
            status_code=400,
        ) from exc

    if decoded.get("purpose") != "password_reset":
        raise APIError("El token proporcionado no es válido para recuperar contraseña.", status_code=400)

    user_id = decoded.get("sub")
    user = db.session.get(User, int(user_id)) if user_id else None
    if user is None or not user.is_active:
        raise APIError("La cuenta asociada no existe o está desactivada.", status_code=404)

    user.set_password(new_password)
    db.session.commit()

    return {"email": user.email}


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


def _send_recovery_email(to_email: str, full_name: str, reset_link: str) -> str:
    """Envía el correo de recuperación por SMTP si está configurado; si no, usa vista local."""
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "587") or "587")
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_password = os.getenv("SMTP_PASSWORD", "").strip()
    smtp_from = os.getenv("SMTP_FROM", smtp_user or "no-reply@helpdesk-ai.local").strip()

    if not (smtp_host and smtp_user and smtp_password):
        current_app.logger.info(
            "Recuperación de contraseña (modo local sin SMTP) para %s: %s",
            to_email,
            reset_link,
        )
        return "local_preview"

    msg = EmailMessage()
    msg["Subject"] = "Recuperación de contraseña — HelpDesk AI"
    msg["From"] = smtp_from
    msg["To"] = to_email
    msg.set_content(
        f"Hola {full_name},\n\n"
        "Recibimos una solicitud para restablecer tu contraseña en HelpDesk AI.\n"
        f"Abre el siguiente enlace (válido por 30 minutos):\n{reset_link}\n\n"
        "Si no solicitaste este cambio, puedes ignorar este mensaje.\n"
    )

    try:
        if smtp_port == 465:
            with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15) as server:
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
        return "smtp"
    except Exception as exc:
        current_app.logger.warning(
            "No se pudo enviar correo SMTP a %s (%s); usando enlace local.",
            to_email,
            exc,
        )
        return "local_preview"


def request_password_reset(email_raw: str, base_url: str) -> dict:
    """Genera un token de recuperación (30 min) y envía el correo correspondiente."""
    email = validate_email(email_raw)
    user = db.session.scalar(db.select(User).where(User.email == email))

    if user is None or not user.is_active:
        return {
            "sent": True,
            "delivery": "none",
            "message": (
                "Si el correo está registrado y activo, recibirás las instrucciones "
                "para restablecer tu contraseña."
            ),
        }

    reset_token = create_access_token(
        identity=str(user.id),
        additional_claims={"purpose": "password_reset"},
        expires_delta=timedelta(minutes=30),
    )
    clean_base = base_url.rstrip("/")
    reset_link = f"{clean_base}/pages/auth.html?reset_token={reset_token}"
    delivery = _send_recovery_email(user.email, user.full_name, reset_link)

    payload = {
        "sent": True,
        "delivery": delivery,
        "message": (
            f"Se envió un correo de recuperación a {user.email}."
            if delivery == "smtp"
            else "Enlace de recuperación generado (modo local sin servidor SMTP configurado)."
        ),
    }
    if delivery != "smtp":
        payload["reset_link"] = reset_link
        payload["reset_token"] = reset_token
    return payload


def reset_password_with_token(data: dict) -> dict:
    """Valida el token de recuperación y actualiza la contraseña en SQLite."""
    token = validate_required_text(data.get("token"), "token", min_length=10, max_length=2000)
    new_password = validate_password(data.get("new_password"))

    try:
        decoded = decode_token(token)
    except Exception as exc:
        raise APIError(
            "El enlace o token de recuperación es inválido o ha expirado.",
            status_code=400,
        ) from exc

    if decoded.get("purpose") != "password_reset":
        raise APIError("El token proporcionado no es válido para recuperar contraseña.", status_code=400)

    user_id = decoded.get("sub")
    user = db.session.get(User, int(user_id)) if user_id else None
    if user is None or not user.is_active:
        raise APIError("La cuenta asociada no existe o está desactivada.", status_code=404)

    user.set_password(new_password)
    db.session.commit()

    return {"email": user.email}
