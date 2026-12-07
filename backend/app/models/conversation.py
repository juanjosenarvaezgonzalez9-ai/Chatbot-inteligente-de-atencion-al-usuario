"""Modelo SQLAlchemy para las sesiones de conversación con el chatbot."""

from datetime import datetime, timezone

from app.extensions import db

STATUS_OPEN = "abierta"
STATUS_CLOSED = "cerrada"
VALID_CONVERSATION_STATUSES = {STATUS_OPEN, STATUS_CLOSED}


class Conversation(db.Model):
    """Sesión de conversación iniciada por un usuario con HelpDesk AI."""

    __tablename__ = "conversations"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(20), nullable=False, default=STATUS_OPEN)
    started_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    ended_at = db.Column(db.DateTime(timezone=True), nullable=True)

    user = db.relationship("User", lazy="joined")
    messages = db.relationship(
        "Message",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.id.asc()",
    )

    def to_dict(self, include_messages: bool = False) -> dict:
        """Serializa la conversación para respuestas JSON."""
        started_iso = None
        if self.started_at:
            started_dt = (
                self.started_at.replace(tzinfo=timezone.utc)
                if self.started_at.tzinfo is None
                else self.started_at
            )
            started_iso = started_dt.isoformat()

        ended_iso = None
        if self.ended_at:
            ended_dt = (
                self.ended_at.replace(tzinfo=timezone.utc)
                if self.ended_at.tzinfo is None
                else self.ended_at
            )
            ended_iso = ended_dt.isoformat()

        data = {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user.full_name if self.user else None,
            "title": self.title,
            "status": self.status,
            "messages_count": len(self.messages),
            "started_at": started_iso,
            "ended_at": ended_iso,
        }
        if include_messages:
            data["messages"] = [message.to_dict() for message in self.messages]
        return data

    def __repr__(self) -> str:
        return f"<Conversation id={self.id} user_id={self.user_id} status={self.status!r}>"
