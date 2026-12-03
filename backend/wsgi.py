"""Punto de entrada WSGI de producción para HelpDesk AI (Waitress / Gunicorn)."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(ROOT_DIR / ".env")

from app import create_app  # noqa: E402

app = create_app("production")

if __name__ == "__main__":
    from waitress import serve

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "5000"))
    print(f"Iniciando HelpDesk AI en servidor WSGI Waitress: http://{host}:{port}")
    serve(app, host=host, port=port)
