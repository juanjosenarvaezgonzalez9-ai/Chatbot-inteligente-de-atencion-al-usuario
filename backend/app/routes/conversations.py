"""Rutas REST para gestión de conversaciones y consulta de mensajes."""

from flask import Blueprint, request

from app.services import (
    close_conversation,
    create_conversation,
    get_conversation_by_id,
    list_conversation_messages,
    list_conversations,
)
from app.utils import auth_required, get_current_user, get_json_body, success_response

conversations_bp = Blueprint("conversations", __name__, url_prefix="/api/conversations")


@conversations_bp.get("")
@auth_required()
def get_conversations():
    """Lista las conversaciones del usuario actual (o todas para administrador)."""
    acting_user = get_current_user()
    status = request.args.get("status")
    user_id_filter = request.args.get("user_id")

    conversations = list_conversations(
        acting_user=acting_user,
        status=status,
        user_id_filter=user_id_filter,
    )
    return success_response(
        data={"conversations": conversations, "total": len(conversations)},
        message="Listado de conversaciones obtenido.",
    )


@conversations_bp.post("")
@auth_required()
def create_conversation_route():
    """Crea una nueva sesión de conversación para el usuario autenticado."""
    data = get_json_body()
    acting_user = get_current_user()
    conversation = create_conversation(user_id=acting_user.id, data=data)
    return success_response(
        data={"conversation": conversation.to_dict()},
        message="Conversación creada correctamente.",
        status_code=201,
    )


@conversations_bp.get("/<int:conversation_id>")
@auth_required()
def get_conversation_route(conversation_id: int):
    """Obtiene una conversación con su historial completo de mensajes."""
    acting_user = get_current_user()
    conversation = get_conversation_by_id(conversation_id, acting_user)
    return success_response(
        data={"conversation": conversation.to_dict(include_messages=True)},
        message="Conversación encontrada.",
    )


@conversations_bp.get("/<int:conversation_id>/messages")
@auth_required()
def get_conversation_messages_route(conversation_id: int):
    """Lista los mensajes registrados dentro de una conversación."""
    acting_user = get_current_user()
    messages = list_conversation_messages(conversation_id, acting_user)
    return success_response(
        data={"messages": messages, "total": len(messages)},
        message="Mensajes de la conversación obtenidos.",
    )


@conversations_bp.patch("/<int:conversation_id>/close")
@conversations_bp.put("/<int:conversation_id>/close")
@auth_required()
def close_conversation_route(conversation_id: int):
    """Cierra una conversación abierta."""
    acting_user = get_current_user()
    conversation = close_conversation(conversation_id, acting_user)
    return success_response(
        data={"conversation": conversation.to_dict()},
        message="Conversación cerrada correctamente.",
    )
