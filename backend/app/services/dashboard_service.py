"""Servicios de estadísticas y métricas reales del Dashboard desde SQLite."""

from sqlalchemy import func

from app.extensions import db
from app.models import (
    ROLE_ADMIN,
    ROLE_USER,
    SENDER_BOT,
    SENDER_USER,
    STATUS_CLOSED,
    STATUS_OPEN,
    AlternativeQuestion,
    Answer,
    Category,
    Conversation,
    Message,
    Question,
    User,
)


def _count(model, *criteria) -> int:
    """Ejecuta un conteo escalar SQLAlchemy 2.x con filtros opcionales."""
    stmt = db.select(func.count(model.id))
    if criteria:
        stmt = stmt.where(*criteria)
    return int(db.session.scalar(stmt) or 0)


def get_dashboard_stats() -> dict:
    """Calcula estadísticas globales de usuarios, conocimiento y chatbot."""
    users_total = _count(User)
    users_active = _count(User, User.is_active.is_(True))
    users_admins = _count(User, User.role == ROLE_ADMIN)
    users_regular = _count(User, User.role == ROLE_USER)

    categories_total = _count(Category)
    categories_active = _count(Category, Category.is_active.is_(True))
    questions_total = _count(Question)
    questions_active = _count(Question, Question.is_active.is_(True))
    alternatives_total = _count(AlternativeQuestion)
    answers_total = _count(Answer)
    answers_active = _count(Answer, Answer.is_active.is_(True))

    conversations_total = _count(Conversation)
    conversations_open = _count(Conversation, Conversation.status == STATUS_OPEN)
    conversations_closed = _count(Conversation, Conversation.status == STATUS_CLOSED)

    messages_total = _count(Message)
    messages_from_users = _count(Message, Message.sender_type == SENDER_USER)
    messages_from_bot = _count(Message, Message.sender_type == SENDER_BOT)
    matched_responses = _count(
        Message,
        Message.sender_type == SENDER_BOT,
        Message.matched_question_id.is_not(None),
    )
    unmatched_responses = messages_from_bot - matched_responses

    match_rate = (
        round((matched_responses / messages_from_bot) * 100, 2)
        if messages_from_bot > 0
        else 0.0
    )

    avg_confidence_raw = db.session.scalar(
        db.select(func.avg(Message.confidence_score)).where(
            Message.sender_type == SENDER_BOT,
            Message.confidence_score.is_not(None),
        )
    )
    average_confidence = (
        round(float(avg_confidence_raw), 4)
        if avg_confidence_raw is not None
        else 0.0
    )

    top_rows = db.session.execute(
        db.select(
            Question.id,
            Question.title,
            Category.name.label("category_name"),
            func.count(Message.id).label("hits"),
        )
        .join(Message, Message.matched_question_id == Question.id)
        .join(Category, Question.category_id == Category.id)
        .where(Message.sender_type == SENDER_BOT)
        .group_by(Question.id, Question.title, Category.name)
        .order_by(func.count(Message.id).desc(), Question.id.asc())
        .limit(5)
    ).all()

    top_questions = [
        {
            "question_id": row.id,
            "title": row.title,
            "category_name": row.category_name,
            "hits": int(row.hits),
        }
        for row in top_rows
    ]

    cat_rows = db.session.execute(
        db.select(
            Category.id,
            Category.name,
            func.count(Question.id).label("total_questions"),
        )
        .outerjoin(Question, Question.category_id == Category.id)
        .group_by(Category.id, Category.name)
        .order_by(func.count(Question.id).desc(), Category.name.asc())
    ).all()

    questions_by_category = [
        {
            "category_id": row.id,
            "category_name": row.name,
            "total_questions": int(row.total_questions),
        }
        for row in cat_rows
    ]

    return {
        "users": {
            "total": users_total,
            "active": users_active,
            "admins": users_admins,
            "regular_users": users_regular,
        },
        "knowledge_base": {
            "categories_total": categories_total,
            "categories_active": categories_active,
            "questions_total": questions_total,
            "questions_active": questions_active,
            "alternatives_total": alternatives_total,
            "answers_total": answers_total,
            "answers_active": answers_active,
        },
        "conversations": {
            "total": conversations_total,
            "open": conversations_open,
            "closed": conversations_closed,
        },
        "messages": {
            "total": messages_total,
            "from_users": messages_from_users,
            "from_bot": messages_from_bot,
            "matched_responses": matched_responses,
            "unmatched_responses": unmatched_responses,
            "match_rate": match_rate,
            "average_confidence": average_confidence,
        },
        "top_questions": top_questions,
        "questions_by_category": questions_by_category,
    }
