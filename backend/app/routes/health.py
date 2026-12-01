"""Rutas de verificación de estado del servidor."""

from flask import Blueprint

from app.utils import success_response

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.get("/health")
def health_check():
    """Retorna el estado operativo del servicio HelpDesk AI."""
    return success_response(
        data={
            "status": "ok",
            "service": "HelpDesk AI",
            "version": "0.1.0",
        },
        message="Servicio activo",
    )
