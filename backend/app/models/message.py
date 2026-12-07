"""Modelo SQLAlchemy para los mensajes intercambiados en una conversación."""

from datetime import datetime, timezone

from app.extensions import db

SENDER_USER = "usuario"
SENDER_BOT = "bot"
VALID_SENDERS = {SENDER_USER, SENDER_BOT}


class Message(db.Model):
    """Mensaje enviado por el usuario o generado localmente por el chatbot."""

    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    conversation_id = db.Column(
        db.Integer,
        db.ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sender_type = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)
    matched_question_id = db.Column(
        db.Integer,
        db.ForeignKey("questions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    confidence_score = db.Column(db.Float, nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    conversation = db.relationship("Conversation", back_populates="messages")
    matched_question = db.relationship("Question", lazy="joined")

    def to_dict(self) -> dict:
        """Serializa el mensaje para respuestas JSON."""
        score = (
            round(float(self.confidence_score), 4)
            if self.confidence_score is not None
            else None
        )
        created_iso = None
        if self.created_at:
            dt = (
                self.created_at.replace(tzinfo=timezone.utc)
                if self.created_at.tzinfo is None
                else self.created_at
            )
            created_iso = dt.isoformat()

        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "sender_type": self.sender_type,
            "content": self.content,
            "matched_question_id": self.matched_question_id,
            "matched_question_title": (
                self.matched_question.title if self.matched_question else None
            ),
            "confidence_score": score,
            "created_at": created_iso,
        }

    def __repr__(self) -> str:
        return (
            f"<Message id={self.id} conversation_id={self.conversation_id} "
            f"sender_type={self.sender_type!r}>"
        )
