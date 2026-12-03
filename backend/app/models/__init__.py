"""Paquete de modelos SQLAlchemy para HelpDesk AI."""

from .alternative_question import AlternativeQuestion
from .answer import Answer
from .category import Category
from .conversation import (
    STATUS_CLOSED,
    STATUS_OPEN,
    VALID_CONVERSATION_STATUSES,
    Conversation,
)
from .message import SENDER_BOT, SENDER_USER, VALID_SENDERS, Message
from .question import Question
from .user import ROLE_ADMIN, ROLE_USER, VALID_ROLES, User

__all__ = [
    "AlternativeQuestion",
    "Answer",
    "Category",
    "Conversation",
    "Message",
    "Question",
    "ROLE_ADMIN",
    "ROLE_USER",
    "SENDER_BOT",
    "SENDER_USER",
    "STATUS_CLOSED",
    "STATUS_OPEN",
    "VALID_CONVERSATION_STATUSES",
    "VALID_ROLES",
    "VALID_SENDERS",
    "User",
]
