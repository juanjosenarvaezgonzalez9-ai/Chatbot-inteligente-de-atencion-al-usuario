"""Rutas REST para la gestión de respuestas de la base de conocimiento."""

from flask import Blueprint, request

from app.models import ROLE_ADMIN
from app.services import (
    create_answer,
    deactivate_answer,
    get_answer_by_id,
    list_answers,
    update_answer,
)
from app.utils import auth_required, get_json_body, roles_required, success_response

answers_bp = Blueprint("answers", __name__, url_prefix="/api")


@answers_bp.get("/answers")
@auth_required()
def get_answers():
    """Lista respuestas filtrando opcionalmente por pregunta o estado activo."""
    question_id = request.args.get("question_id")
    is_active = request.args.get("is_active")

    answers = list_answers(question_id=question_id, is_active=is_active)
    return success_response(
        data={"answers": answers, "total": len(answers)},
        message="Listado de respuestas obtenido.",
    )


@answers_bp.get("/questions/<int:question_id>/answers")
@auth_required()
def get_question_answers(question_id: int):
    """Lista las respuestas asociadas a una pregunta frecuente específica."""
    is_active = request.args.get("is_active")
    answers = list_answers(
        question_id=question_id,
        is_active=is_active,
        verify_question_exists=True,
    )
    return success_response(
        data={"answers": answers, "total": len(answers)},
        message="Listado de respuestas obtenido.",
    )


@answers_bp.post("/answers")
@roles_required(ROLE_ADMIN)
def create_answer_route():
    """Crea una nueva respuesta indicando 'question_id' en el cuerpo JSON."""
    data = get_json_body()
    answer = create_answer(data=data)
    return success_response(
        data={"answer": answer.to_dict()},
        message="Respuesta creada correctamente.",
        status_code=201,
    )


@answers_bp.post("/questions/<int:question_id>/answers")
@roles_required(ROLE_ADMIN)
def create_question_answer_route(question_id: int):
    """Crea una nueva respuesta vinculada directamente a la pregunta indicada en la ruta."""
    data = get_json_body()
    answer = create_answer(data=data, question_id=question_id)
    return success_response(
        data={"answer": answer.to_dict()},
        message="Respuesta creada correctamente.",
        status_code=201,
    )


@answers_bp.get("/answers/<int:answer_id>")
@auth_required()
def get_answer_route(answer_id: int):
    """Obtiene el detalle de una respuesta por su ID."""
    answer = get_answer_by_id(answer_id)
    return success_response(
        data={"answer": answer.to_dict()},
        message="Respuesta encontrada.",
    )


@answers_bp.put("/answers/<int:answer_id>")
@roles_required(ROLE_ADMIN)
def update_answer_route(answer_id: int):
    """Actualiza el contenido o estado de una respuesta existente."""
    data = get_json_body()
    answer = update_answer(answer_id=answer_id, data=data)
    return success_response(
        data={"answer": answer.to_dict()},
        message="Respuesta actualizada correctamente.",
    )


@answers_bp.delete("/answers/<int:answer_id>")
@roles_required(ROLE_ADMIN)
def deactivate_answer_route(answer_id: int):
    """Desactiva lógicamente una respuesta."""
    answer = deactivate_answer(answer_id=answer_id)
    return success_response(
        data={"answer": answer.to_dict()},
        message="Respuesta desactivada correctamente.",
    )
