"""Rutas REST para preguntas frecuentes y preguntas alternativas."""

from flask import Blueprint, request

from app.models import ROLE_ADMIN
from app.services import (
    add_alternative,
    create_question,
    deactivate_question,
    delete_alternative,
    get_question_by_id,
    list_alternatives,
    list_questions,
    update_alternative,
    update_question,
)
from app.utils import (
    auth_required,
    get_current_user,
    get_json_body,
    roles_required,
    success_response,
)

questions_bp = Blueprint("questions", __name__, url_prefix="/api")


@questions_bp.get("/questions")
@auth_required()
def get_questions():
    """Lista preguntas frecuentes con filtros opcionales por categoría, estado o texto."""
    category_id = request.args.get("category_id")
    is_active = request.args.get("is_active")
    search = request.args.get("search")

    questions = list_questions(
        category_id=category_id,
        is_active=is_active,
        search=search,
    )
    return success_response(
        data={"questions": questions, "total": len(questions)},
        message="Listado de preguntas frecuentes obtenido.",
    )


@questions_bp.get("/questions/<int:question_id>")
@auth_required()
def get_question_route(question_id: int):
    """Obtiene el detalle completo de una pregunta frecuente con alternativas y respuestas."""
    question = get_question_by_id(question_id)
    return success_response(
        data={"question": question.to_dict(include_relations=True)},
        message="Pregunta frecuente encontrada.",
    )


@questions_bp.post("/questions")
@roles_required(ROLE_ADMIN)
def create_question_route():
    """Crea una nueva pregunta frecuente (solo administradores)."""
    data = get_json_body()
    acting_user = get_current_user()
    question = create_question(data=data, created_by=acting_user.id)
    return success_response(
        data={"question": question.to_dict(include_relations=True)},
        message="Pregunta frecuente creada correctamente.",
        status_code=201,
    )


@questions_bp.put("/questions/<int:question_id>")
@roles_required(ROLE_ADMIN)
def update_question_route(question_id: int):
    """Actualiza una pregunta frecuente existente (solo administradores)."""
    data = get_json_body()
    question = update_question(question_id=question_id, data=data)
    return success_response(
        data={"question": question.to_dict(include_relations=True)},
        message="Pregunta frecuente actualizada correctamente.",
    )


@questions_bp.delete("/questions/<int:question_id>")
@roles_required(ROLE_ADMIN)
def deactivate_question_route(question_id: int):
    """Desactiva lógicamente una pregunta frecuente (solo administradores)."""
    question = deactivate_question(question_id=question_id)
    return success_response(
        data={"question": question.to_dict()},
        message="Pregunta frecuente desactivada correctamente.",
    )


@questions_bp.get("/questions/<int:question_id>/alternatives")
@auth_required()
def get_alternatives_route(question_id: int):
    """Lista las preguntas alternativas asociadas a una pregunta frecuente."""
    alternatives = list_alternatives(question_id=question_id)
    return success_response(
        data={"alternatives": alternatives, "total": len(alternatives)},
        message="Listado de preguntas alternativas obtenido.",
    )


@questions_bp.post("/questions/<int:question_id>/alternatives")
@roles_required(ROLE_ADMIN)
def add_alternative_route(question_id: int):
    """Agrega una formulación alternativa a una pregunta frecuente."""
    data = get_json_body()
    alternative = add_alternative(question_id=question_id, data=data)
    return success_response(
        data={"alternative": alternative.to_dict()},
        message="Pregunta alternativa agregada correctamente.",
        status_code=201,
    )


@questions_bp.put("/alternatives/<int:alternative_id>")
@roles_required(ROLE_ADMIN)
def update_alternative_route(alternative_id: int):
    """Actualiza una pregunta alternativa existente."""
    data = get_json_body()
    alternative = update_alternative(alternative_id=alternative_id, data=data)
    return success_response(
        data={"alternative": alternative.to_dict()},
        message="Pregunta alternativa actualizada correctamente.",
    )


@questions_bp.delete("/alternatives/<int:alternative_id>")
@roles_required(ROLE_ADMIN)
def delete_alternative_route(alternative_id: int):
    """Elimina una pregunta alternativa existente."""
    delete_alternative(alternative_id=alternative_id)
    return success_response(
        data={"deleted_id": alternative_id},
        message="Pregunta alternativa eliminada correctamente.",
    )
