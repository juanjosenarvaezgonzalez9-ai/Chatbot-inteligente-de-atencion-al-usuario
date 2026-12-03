"""Registro centralizado de Blueprints de la API."""

from .answers import answers_bp
from .auth import auth_bp
from .categories import categories_bp
from .chatbot import chatbot_bp
from .conversations import conversations_bp
from .dashboard import dashboard_bp
from .health import health_bp
from .questions import questions_bp
from .users import users_bp


def register_blueprints(app) -> None:
    """Registra todos los Blueprints activos en la aplicación Flask."""
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(questions_bp)
    app.register_blueprint(answers_bp)
    app.register_blueprint(chatbot_bp)
    app.register_blueprint(conversations_bp)
    app.register_blueprint(dashboard_bp)
