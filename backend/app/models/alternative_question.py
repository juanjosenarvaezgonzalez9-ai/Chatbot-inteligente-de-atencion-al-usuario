"""Modelo SQLAlchemy para preguntas alternativas asociadas a una FAQ."""

from datetime import datetime, timezone

from app.extensions import db


class AlternativeQuestion(db.Model):
    """Variante o formulación alternativa de una pregunta frecuente."""

    __tablename__ = "alternative_questions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    question_id = db.Column(
        db.Integer,
        db.ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    text = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    question = db.relationship("Question", back_populates="alternatives")

    def to_dict(self) -> dict:
        """Serializa la pregunta alternativa en formato JSON."""
        return {
            "id": self.id,
            "question_id": self.question_id,
            "text": self.text,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<AlternativeQuestion id={self.id} question_id={self.question_id}>"
