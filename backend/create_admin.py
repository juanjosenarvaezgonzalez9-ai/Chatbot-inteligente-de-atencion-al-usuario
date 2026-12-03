"""Script CLI para crear un usuario administrador inicial en SQLite."""

import argparse
import getpass
import sys
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(ROOT_DIR / ".env")

from app import create_app  # noqa: E402
from app.models import ROLE_ADMIN  # noqa: E402
from app.services import create_user  # noqa: E402
from app.utils import APIError  # noqa: E402


def parse_args() -> argparse.Namespace:
    """Procesa los argumentos de línea de comandos para crear un administrador."""
    parser = argparse.ArgumentParser(
        description="Crea un usuario con rol administrador en HelpDesk AI.",
    )
    parser.add_argument("--name", help="Nombre completo del administrador.")
    parser.add_argument("--email", help="Correo electrónico del administrador.")
    parser.add_argument(
        "--password",
        help="Contraseña (si se omite, se solicitará de forma segura por consola).",
    )
    return parser.parse_args()


def main() -> int:
    """Ejecuta la creación segura del usuario administrador."""
    args = parse_args()
    full_name = args.name or input("Nombre completo del administrador: ").strip()
    email = args.email or input("Correo electrónico del administrador: ").strip()
    password = args.password or getpass.getpass(
        "Contraseña (mínimo 8 caracteres, letras y números): "
    )

    app = create_app()
    with app.app_context():
        try:
            user = create_user(
                {
                    "full_name": full_name,
                    "email": email,
                    "password": password,
                    "role": ROLE_ADMIN,
                    "is_active": True,
                }
            )
        except APIError as exc:
            print(f"Error: {exc.message}", file=sys.stderr)
            return 1

        print(f"Administrador creado correctamente: {user.full_name} ({user.email})")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
