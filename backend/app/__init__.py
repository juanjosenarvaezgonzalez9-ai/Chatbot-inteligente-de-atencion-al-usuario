"""Application Factory principal de HelpDesk AI."""

from flask import Flask, send_from_directory

from . import models  # noqa: F401
from .config import get_config
from .config.settings import INSTANCE_DIR, ROOT_DIR
from .extensions import cors, db, jwt
from .routes import register_blueprints
from .utils import register_error_handlers, register_jwt_handlers

FRONTEND_DIR = ROOT_DIR / "frontend"


def create_app(config_name: str | None = None) -> Flask:
    """Crea y configura una instancia de la aplicación Flask."""
    app = Flask(
        __name__,
        instance_path=str(INSTANCE_DIR),
        static_folder=None,
    )

    config_class = get_config(config_name)
    app.config.from_object(config_class)

    if not app.config.get("TESTING", False):
        INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    jwt.init_app(app)
    register_jwt_handlers(jwt)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    register_blueprints(app)
    register_error_handlers(app)
    _register_frontend_routes(app)

    if not app.config.get("TESTING", False):
        with app.app_context():
            db.create_all()

    return app


def _register_frontend_routes(app: Flask) -> None:
    """Sirve los archivos del frontend estático sin interferir con /api/*."""

    @app.get("/")
    def serve_index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/assets/<path:filename>")
    def serve_assets(filename: str):
        return send_from_directory(FRONTEND_DIR / "assets", filename)

    @app.get("/pages/<path:filename>")
    def serve_pages(filename: str):
        return send_from_directory(FRONTEND_DIR / "pages", filename)
