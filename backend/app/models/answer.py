"""Modelo SQLAlchemy para respuestas de la base de conocimiento."""

from datetime import datetime, timezone

from app.extensions import db


class Answer(db.Model):
    """Respuesta registrada para una pregunta frecuente."""

    __tablename__ = "answers"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    question_id = db.Column(
        db.Integer,
        db.ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content = db.Column(db.Text, nullable=False)
    is_primary = db.Column(db.Boolean, nullable=False, default=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    question = db.relationship("Question", back_populates="answers")

    def to_dict(self) -> dict:
        """Serializa la respuesta en formato JSON."""
        return {
            "id": self.id,
            "question_id": self.question_id,
            "content": self.content,
            "is_primary": self.is_primary,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return f"<Answer id={self.id} question_id={self.question_id} is_primary={self.is_primary}>"
