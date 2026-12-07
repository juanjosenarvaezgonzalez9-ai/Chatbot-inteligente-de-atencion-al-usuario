"""Servicios de negocio para preguntas frecuentes y preguntas alternativas."""

from sqlalchemy import func, or_

from app.extensions import db
from app.models import AlternativeQuestion, Category, Question
from app.utils.errors import APIError
from app.utils.validators import (
    parse_active_filter,
    validate_boolean,
    validate_keywords,
    validate_positive_int,
    validate_required_text,
)


def _get_active_category_or_error(category_id: int) -> Category:
    """Obtiene una categoría existente y verifica que se encuentre activa."""
    category = db.session.get(Category, category_id)
    if category is None:
        raise APIError("Categoría no encontrada.", status_code=404)
    if not category.is_active:
        raise APIError(
            "La categoría seleccionada se encuentra inactiva.",
            status_code=400,
        )
    return category


def _ensure_unique_question_title(
    category_id: int,
    title: str,
    exclude_question_id: int | None = None,
) -> None:
    """Evita preguntas duplicadas dentro de una misma categoría."""
    query = db.select(Question).where(
        Question.category_id == category_id,
        func.lower(Question.title) == title.lower(),
    )
    if exclude_question_id is not None:
        query = query.where(Question.id != exclude_question_id)

    if db.session.scalar(query) is not None:
        raise APIError(
            "Ya existe una pregunta con ese título en la categoría seleccionada.",
            status_code=409,
        )


def _ensure_unique_alternative_text(
    question: Question,
    text: str,
    exclude_alternative_id: int | None = None,
) -> None:
    """Evita formulaciones alternativas duplicadas o iguales al título principal."""
    normalized = text.lower()
    if question.title.lower() == normalized:
        raise APIError(
            "La pregunta alternativa no puede ser idéntica al título principal.",
            status_code=409,
        )

    query = db.select(AlternativeQuestion).where(
        AlternativeQuestion.question_id == question.id,
        func.lower(AlternativeQuestion.text) == normalized,
    )
    if exclude_alternative_id is not None:
        query = query.where(AlternativeQuestion.id != exclude_alternative_id)

    if db.session.scalar(query) is not None:
        raise APIError(
            "Esa pregunta alternativa ya existe para esta pregunta frecuente.",
            status_code=409,
        )


def list_questions(
    category_id=None,
    is_active=None,
    search: str | None = None,
) -> list[dict]:
    """Lista preguntas frecuentes aplicando filtros opcionales."""
    stmt = db.select(Question).order_by(Question.id.desc())

    if category_id is not None and str(category_id).strip() != "":
        parsed_cat_id = validate_positive_int(category_id, "category_id")
        stmt = stmt.where(Question.category_id == parsed_cat_id)

    parsed_active = parse_active_filter(is_active)
    if parsed_active is not None:
        stmt = stmt.where(Question.is_active.is_(parsed_active))

    if search is not None and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Question.title.ilike(pattern),
                Question.keywords.ilike(pattern),
            )
        )

    questions = db.session.scalars(stmt).all()
    return [question.to_dict() for question in questions]


def get_question_by_id(question_id: int) -> Question:
    """Obtiene una pregunta frecuente por su ID o lanza 404."""
    question = db.session.get(Question, question_id)
    if question is None:
        raise APIError("Pregunta frecuente no encontrada.", status_code=404)
    return question


def create_question(data: dict, created_by: int) -> Question:
    """Crea una nueva pregunta frecuente asociada a una categoría activa."""
    category_id = validate_positive_int(data.get("category_id"), "category_id")
    _get_active_category_or_error(category_id)

    title = validate_required_text(data.get("title"), "title", min_length=3, max_length=255)
    keywords = validate_keywords(data.get("keywords"))
    is_active = validate_boolean(data.get("is_active", True), "is_active")

    _ensure_unique_question_title(category_id=category_id, title=title)

    question = Question(
        category_id=category_id,
        title=title,
        keywords=keywords,
        is_active=is_active,
        created_by=created_by,
    )
    db.session.add(question)
    db.session.commit()
    return question


def update_question(question_id: int, data: dict) -> Question:
    """Actualiza categoría, título, palabras clave o estado de una pregunta."""
    question = get_question_by_id(question_id)

    updatable_keys = {"category_id", "title", "keywords", "is_active"}
    if not any(key in data for key in updatable_keys):
        raise APIError(
            "Debes enviar al menos un campo válido para actualizar.",
            status_code=400,
        )

    target_category_id = question.category_id
    if "category_id" in data:
        target_category_id = validate_positive_int(data.get("category_id"), "category_id")
        if target_category_id != question.category_id:
            _get_active_category_or_error(target_category_id)

    target_title = question.title
    if "title" in data:
        target_title = validate_required_text(
            data.get("title"),
            "title",
            min_length=3,
            max_length=255,
        )

    if target_category_id != question.category_id or target_title != question.title:
        _ensure_unique_question_title(
            category_id=target_category_id,
            title=target_title,
            exclude_question_id=question.id,
        )

    question.category_id = target_category_id
    question.title = target_title

    if "keywords" in data:
        question.keywords = validate_keywords(data.get("keywords"))

    if "is_active" in data:
        question.is_active = validate_boolean(data.get("is_active"), "is_active")

    db.session.commit()
    return question


def deactivate_question(question_id: int) -> Question:
    """Desactiva lógicamente una pregunta frecuente."""
    question = get_question_by_id(question_id)
    question.is_active = False
    db.session.commit()
    return question


def list_alternatives(question_id: int) -> list[dict]:
    """Lista las preguntas alternativas registradas para una pregunta."""
    question = get_question_by_id(question_id)
    return [alt.to_dict() for alt in question.alternatives]


def add_alternative(question_id: int, data: dict) -> AlternativeQuestion:
    """Agrega una formulación alternativa a una pregunta frecuente."""
    question = get_question_by_id(question_id)
    text = validate_required_text(data.get("text"), "text", min_length=3, max_length=255)
    _ensure_unique_alternative_text(question=question, text=text)

    alternative = AlternativeQuestion(question_id=question.id, text=text)
    db.session.add(alternative)
    db.session.commit()
    return alternative


def update_alternative(alternative_id: int, data: dict) -> AlternativeQuestion:
    """Actualiza el texto de una pregunta alternativa."""
    alternative = db.session.get(AlternativeQuestion, alternative_id)
    if alternative is None:
        raise APIError("Pregunta alternativa no encontrada.", status_code=404)

    text = validate_required_text(data.get("text"), "text", min_length=3, max_length=255)
    _ensure_unique_alternative_text(
        question=alternative.question,
        text=text,
        exclude_alternative_id=alternative.id,
    )

    alternative.text = text
    db.session.commit()
    return alternative


def delete_alternative(alternative_id: int) -> None:
    """Elimina una pregunta alternativa existente."""
    alternative = db.session.get(AlternativeQuestion, alternative_id)
    if alternative is None:
        raise APIError("Pregunta alternativa no encontrada.", status_code=404)

    db.session.delete(alternative)
    db.session.commit()
