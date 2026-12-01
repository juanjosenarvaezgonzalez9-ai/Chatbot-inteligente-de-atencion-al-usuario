"""Registro centralizado de Blueprints de la API."""

from .health import health_bp


def register_blueprints(app) -> None:
    """Registra todos los Blueprints activos en la aplicación Flask."""
    app.register_blueprint(health_bp)
