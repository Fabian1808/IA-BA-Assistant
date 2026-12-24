#!/usr/bin/env python3
"""Inicializa directorios y crea un .env local sin secretos por defecto."""
from __future__ import annotations

import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def create_directories() -> None:
    for relative in ("backend/uploads", "backend/processed_data", "frontend", "data"):
        (ROOT / relative).mkdir(parents=True, exist_ok=True)
        print(f"Directorio listo: {relative}")


def create_env_file() -> None:
    env_path = ROOT / ".env"
    if env_path.exists():
        print(".env ya existe; no se modifica.")
        return
    env_path.write_text(
        "\n".join(
            [
                f"SECRET_KEY={secrets.token_urlsafe(48)}",
                "ACCESS_TOKEN_EXPIRE_MINUTES=30",
                "DATABASE_URL=sqlite:///./data/ai_ba.db",
                "CORS_ORIGINS=http://localhost:8501,http://127.0.0.1:8501",
                "BACKEND_HOST=127.0.0.1",
                "BACKEND_PORT=8000",
                "BACKEND_URL=http://127.0.0.1:8000",
                "UPLOAD_FOLDER=backend/uploads",
                "PROCESSED_DATA_FOLDER=backend/processed_data",
                "MAX_UPLOAD_MB=25",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(".env creado con un SECRET_KEY aleatorio.")


def main() -> int:
    create_directories()
    create_env_file()
    print("\nSiguientes pasos:")
    print("  pip install -r requirements.txt")
    print("  cd backend && python main.py")
    print("  streamlit run frontend/app.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
