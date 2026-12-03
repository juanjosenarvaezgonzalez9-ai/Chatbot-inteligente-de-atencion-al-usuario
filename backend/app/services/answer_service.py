"""Servicios de negocio para el CRUD de respuestas de la base de conocimiento."""

from app.extensions import db
from app.models import Answer, Question
from app.utils.errors import APIError
from app.utils.validators import (
    parse_active_filter,
    validate_boolean,
    validate_positive_int,
    validate_required_text,
)


def _clear_other_primary_answers(question_id: int, exclude_answer_id: int | None = None) -> None:
    """Asegura una única respuesta marcada como principal por pregunta."""
    stmt = db.select(Answer).where(
        Answer.question_id == question_id,
        Answer.is_primary.is_(True),
    )
    if exclude_answer_id is not None:
        stmt = stmt.where(Answer.id != exclude_answer_id)

    for other in db.session.scalars(stmt).all():
        other.is_primary = False


def list_answers(
    question_id=None,
    is_active=None,
    verify_question_exists: bool = False,
) -> list[dict]:
    """Lista respuestas filtrando opcionalmente por pregunta y estado."""
    stmt = db.select(Answer).order_by(Answer.is_primary.desc(), Answer.id.asc())

    if question_id is not None and str(question_id).strip() != "":
        parsed_question_id = validate_positive_int(question_id, "question_id")
        if verify_question_exists and db.session.get(Question, parsed_question_id) is None:
            raise APIError("Pregunta frecuente no encontrada.", status_code=404)
        stmt = stmt.where(Answer.question_id == parsed_question_id)

    parsed_active = parse_active_filter(is_active)
    if parsed_active is not None:
        stmt = stmt.where(Answer.is_active.is_(parsed_active))

    answers = db.session.scalars(stmt).all()
    return [answer.to_dict() for answer in answers]


def get_answer_by_id(answer_id: int) -> Answer:
    """Obtiene una respuesta por su ID o lanza 404 si no existe."""
    answer = db.session.get(Answer, answer_id)
    if answer is None:
        raise APIError("Respuesta no encontrada.", status_code=404)
    return answer


def create_answer(data: dict, question_id: int | None = None) -> Answer:
    """Crea una nueva respuesta vinculada a una pregunta frecuente existente."""
    raw_question_id = question_id if question_id is not None else data.get("question_id")
    parsed_question_id = validate_positive_int(raw_question_id, "question_id")

    question = db.session.get(Question, parsed_question_id)
    if question is None:
        raise APIError("Pregunta frecuente no encontrada.", status_code=404)

    content = validate_required_text(
        data.get("content"),
        "content",
        min_length=3,
        max_length=5000,
        collapse_whitespace=False,
    )
    is_active = validate_boolean(data.get("is_active", True), "is_active")
    is_primary = validate_boolean(data.get("is_primary", True), "is_primary")

    if is_primary and not is_active:
        raise APIError(
            "Una respuesta inactiva no puede marcarse como respuesta principal.",
            status_code=400,
        )

    if is_primary:
        _clear_other_primary_answers(question.id)

    answer = Answer(
        question_id=question.id,
        content=content,
        is_primary=is_primary,
        is_active=is_active,
    )
    db.session.add(answer)
    db.session.commit()
    return answer


def update_answer(answer_id: int, data: dict) -> Answer:
    """Actualiza el contenido o estado de una respuesta existente."""
    answer = get_answer_by_id(answer_id)

    updatable_keys = {"content", "is_primary", "is_active"}
    if not any(key in data for key in updatable_keys):
        raise APIError(
            "Debes enviar al menos un campo válido para actualizar.",
            status_code=400,
        )

    if "content" in data:
        answer.content = validate_required_text(
            data.get("content"),
            "content",
            min_length=3,
            max_length=5000,
            collapse_whitespace=False,
        )

    new_active = (
        validate_boolean(data.get("is_active"), "is_active")
        if "is_active" in data
        else answer.is_active
    )

    if "is_primary" in data:
        new_primary = validate_boolean(data.get("is_primary"), "is_primary")
    elif not new_active:
        new_primary = False
    else:
        new_primary = answer.is_primary

    if new_primary and not new_active:
        raise APIError(
            "Una respuesta inactiva no puede marcarse como respuesta principal.",
            status_code=400,
        )

    if new_primary:
        _clear_other_primary_answers(answer.question_id, exclude_answer_id=answer.id)

    answer.is_active = new_active
    answer.is_primary = new_primary

    db.session.commit()
    return answer


def deactivate_answer(answer_id: int) -> Answer:
    """Desactiva lógicamente una respuesta."""
    answer = get_answer_by_id(answer_id)
    answer.is_active = False
    answer.is_primary = False
    db.session.commit()
    return answer
