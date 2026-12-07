"""Definición de configuraciones por entorno para HelpDesk AI."""

import os
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]  # backend/
ROOT_DIR = BASE_DIR.parent
INSTANCE_DIR = BASE_DIR / "instance"
DEFAULT_SQLITE_PATH = INSTANCE_DIR / "helpdesk_ai.db"


class BaseConfig:
    """Configuración base compartida por todos los entornos."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-helpdesk-ai-2026-local")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret-key-helpdesk-ai-2026")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")
    CHATBOT_CONFIDENCE_THRESHOLD = float(os.getenv("CHATBOT_CONFIDENCE_THRESHOLD", "0.25"))
    CHATBOT_SUGGESTION_THRESHOLD = float(os.getenv("CHATBOT_SUGGESTION_THRESHOLD", "0.10"))
    GEMINI_ENABLED = os.getenv("GEMINI_ENABLED", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"


class DevelopmentConfig(BaseConfig):
    """Configuración para entorno de desarrollo local."""

    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{DEFAULT_SQLITE_PATH.as_posix()}",
    )


class TestingConfig(BaseConfig):
    """Configuración aislada para pruebas automatizadas con SQLite en memoria."""

    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "test-jwt-secret-key-helpdesk-ai-2026"
    GEMINI_ENABLED = False
    GEMINI_API_KEY = ""


class ProductionConfig(BaseConfig):
    """Configuración para despliegue en producción."""

    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{DEFAULT_SQLITE_PATH.as_posix()}",
    )


CONFIG_BY_NAME = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(config_name: str | None = None):
    """Obtiene la clase de configuración según el entorno solicitado o FLASK_ENV."""
    env_name = (config_name or os.getenv("FLASK_ENV", "development")).strip().lower()
    return CONFIG_BY_NAME.get(env_name, DevelopmentConfig)
