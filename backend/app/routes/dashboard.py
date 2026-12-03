"""Rutas REST para estadísticas del Dashboard administrativo."""

from flask import Blueprint

from app.models import ROLE_ADMIN
from app.services import get_dashboard_stats
from app.utils import roles_required, success_response

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.get("/stats")
@roles_required(ROLE_ADMIN)
def dashboard_stats():
    """Retorna estadísticas consolidadas del sistema (solo administradores)."""
    stats = get_dashboard_stats()
    return success_response(
        data=stats,
        message="Estadísticas del dashboard obtenidas.",
    )
