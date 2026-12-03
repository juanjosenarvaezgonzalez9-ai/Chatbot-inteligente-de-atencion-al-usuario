"""Modelo SQLAlchemy para preguntas frecuentes de la base de conocimiento."""

from datetime import datetime, timezone

from app.extensions import db


class Question(db.Model):
    """Pregunta frecuente principal indexada para el motor local del chatbot."""

    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    title = db.Column(db.String(255), nullable=False)
    keywords = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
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

    category = db.relationship("Category", lazy="joined")
    creator = db.relationship("User", lazy="joined")
    alternatives = db.relationship(
        "AlternativeQuestion",
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="AlternativeQuestion.id.asc()",
    )
    answers = db.relationship(
        "Answer",
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="Answer.id.asc()",
    )

    @property
    def keywords_list(self) -> list[str]:
        """Retorna las palabras clave separadas como lista limpia."""
        if not self.keywords:
            return []
        return [item.strip() for item in self.keywords.split(",") if item.strip()]

    def to_dict(self, include_relations: bool = False) -> dict:
        """Serializa la pregunta frecuente para respuestas JSON."""
        data = {
            "id": self.id,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else None,
            "title": self.title,
            "keywords": self.keywords,
            "keywords_list": self.keywords_list,
            "is_active": self.is_active,
            "created_by": self.created_by,
            "alternatives_count": len(self.alternatives),
            "answers_count": len(self.answers),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_relations:
            data["alternatives"] = [alt.to_dict() for alt in self.alternatives]
            data["answers"] = [ans.to_dict() for ans in self.answers]
        return data

    def __repr__(self) -> str:
        return f"<Question id={self.id} title={self.title!r}>"
