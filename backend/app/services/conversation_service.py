"""Servicios de negocio para el registro y consulta de conversaciones y mensajes."""

from datetime import datetime, timezone

from app.extensions import db
from app.models import (
    ROLE_ADMIN,
    STATUS_CLOSED,
    STATUS_OPEN,
    VALID_CONVERSATION_STATUSES,
    Conversation,
    User,
)
from app.utils.errors import APIError
from app.utils.validators import validate_positive_int, validate_required_text


def _validate_status_filter(raw_status: str | None) -> str | None:
    """Valida el parámetro opcional de estado de conversación."""
    if raw_status is None or not raw_status.strip():
        return None

    cleaned = raw_status.strip().lower()
    if cleaned not in VALID_CONVERSATION_STATUSES:
        allowed = ", ".join(sorted(VALID_CONVERSATION_STATUSES))
        raise APIError(
            f"Estado de conversación inválido. Valores permitidos: {allowed}.",
            status_code=400,
        )
    return cleaned


def _ensure_conversation_access(conversation: Conversation, acting_user: User) -> None:
    """Verifica que el usuario sea propietario de la conversación o administrador."""
    if acting_user.role != ROLE_ADMIN and conversation.user_id != acting_user.id:
        raise APIError(
            "No tienes permisos para acceder a esta conversación.",
            status_code=403,
        )


def list_conversations(
    acting_user: User,
    status: str | None = None,
    user_id_filter=None,
) -> list[dict]:
    """Lista conversaciones según rol del usuario y filtros opcionales."""
    stmt = db.select(Conversation).order_by(Conversation.id.desc())

    validated_status = _validate_status_filter(status)
    if validated_status is not None:
        stmt = stmt.where(Conversation.status == validated_status)

    if acting_user.role == ROLE_ADMIN:
        if user_id_filter is not None and str(user_id_filter).strip() != "":
            parsed_user_id = validate_positive_int(user_id_filter, "user_id")
            stmt = stmt.where(Conversation.user_id == parsed_user_id)
    else:
        stmt = stmt.where(Conversation.user_id == acting_user.id)

    conversations = db.session.scalars(stmt).all()
    return [conv.to_dict() for conv in conversations]


def create_conversation(user_id: int, data: dict | None = None) -> Conversation:
    """Crea una nueva sesión de conversación abierta para el usuario."""
    payload = data or {}
    raw_title = payload.get("title")
    if raw_title is None or (isinstance(raw_title, str) and not raw_title.strip()):
        title = "Nueva conversación"
    else:
        title = validate_required_text(raw_title, "title", min_length=2, max_length=150)

    conversation = Conversation(
        user_id=user_id,
        title=title,
        status=STATUS_OPEN,
    )
    db.session.add(conversation)
    db.session.commit()
    return conversation


def get_conversation_by_id(conversation_id: int, acting_user: User) -> Conversation:
    """Obtiene una conversación verificando existencia y permisos de acceso."""
    conversation = db.session.get(Conversation, conversation_id)
    if conversation is None:
        raise APIError("Conversación no encontrada.", status_code=404)

    _ensure_conversation_access(conversation, acting_user)
    return conversation


def close_conversation(conversation_id: int, acting_user: User) -> Conversation:
    """Cierra una conversación abierta registrando la fecha de finalización."""
    conversation = get_conversation_by_id(conversation_id, acting_user)
    if conversation.status != STATUS_CLOSED:
        conversation.status = STATUS_CLOSED
        conversation.ended_at = datetime.now(timezone.utc)
        db.session.commit()
    return conversation


def list_conversation_messages(conversation_id: int, acting_user: User) -> list[dict]:
    """Retorna el historial ordenado de mensajes de una conversación."""
    conversation = get_conversation_by_id(conversation_id, acting_user)
    return [message.to_dict() for message in conversation.messages]
