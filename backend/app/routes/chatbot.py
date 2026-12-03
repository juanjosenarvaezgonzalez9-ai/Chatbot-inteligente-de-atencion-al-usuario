"""Rutas REST para consultas y búsqueda inteligente en el Chatbot local."""

from flask import Blueprint, request

from app.services import ask_chatbot, search_knowledge_base
from app.utils import auth_required, get_current_user, get_json_body, success_response

chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/api/chatbot")


@chatbot_bp.post("/ask")
@auth_required()
def ask():
    """Procesa una pregunta del usuario, guarda los mensajes y responde localmente."""
    data = get_json_body()
    acting_user = get_current_user()
    result = ask_chatbot(acting_user=acting_user, data=data)
    return success_response(
        data=result,
        message="Consulta procesada correctamente.",
    )


@chatbot_bp.get("/search")
@auth_required()
def search():
    """Realiza una búsqueda inteligente en la base de conocimiento sin crear mensajes."""
    query = request.args.get("q")
    limit = request.args.get("limit", 5)
    result = search_knowledge_base(query_text=query, limit=limit)
    return success_response(
        data=result,
        message="Búsqueda inteligente completada.",
    )
