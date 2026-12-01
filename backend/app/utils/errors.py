"""Manejo centralizado de excepciones y errores HTTP en formato JSON."""

from werkzeug.exceptions import HTTPException

from .responses import error_response


class APIError(Exception):
    """Excepción controlada para errores de negocio o validación en la API."""

    def __init__(self, message: str, status_code: int = 400, details=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details


def register_error_handlers(app) -> None:
    """Registra los manejadores globales de error en la aplicación Flask."""

    @app.errorhandler(APIError)
    def handle_api_error(error: APIError):
        return error_response(
            message=error.message,
            status_code=error.status_code,
            details=error.details,
        )

    @app.errorhandler(400)
    def handle_bad_request(error):
        return error_response("Solicitud inválida o mal formada.", status_code=400)

    @app.errorhandler(401)
    def handle_unauthorized(error):
        return error_response("No autorizado. Inicia sesión para continuar.", status_code=401)

    @app.errorhandler(403)
    def handle_forbidden(error):
        return error_response("No tienes permisos para realizar esta acción.", status_code=403)

    @app.errorhandler(404)
    def handle_not_found(error):
        return error_response("Recurso o ruta no encontrada.", status_code=404)

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return error_response("Método HTTP no permitido para esta ruta.", status_code=405)

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        return error_response(
            message=error.description or "Error en la solicitud HTTP.",
            status_code=error.code or 500,
        )

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Error inesperado en la aplicación: %s", error)
        return error_response("Error interno del servidor.", status_code=500)
