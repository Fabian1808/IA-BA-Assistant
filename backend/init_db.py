"""Inicialización de la base de datos.

Por defecto usa SQLite local (``sqlite:///./data/ai_ba.db``). Para PostgreSQL,
define ``DATABASE_URL`` en el entorno o en ``.env``.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine

from models import Base

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/ai_ba.db")


def _masked_url(url: str) -> str:
    if "@" in url and "://" in url:
        scheme, rest = url.split("://", 1)
        credentials, host = rest.split("@", 1)
        user = credentials.split(":", 1)[0]
        return f"{scheme}://{user}:***@{host}"
    return url


def init_database(url: str | None = None):
    """Crea todas las tablas en la base configurada."""
    db_url = url or DATABASE_URL
    if db_url.startswith("sqlite:///"):
        Path(db_url.replace("sqlite:///", "", 1)).parent.mkdir(
            parents=True, exist_ok=True
        )
    engine = create_engine(
        db_url,
        connect_args={"check_same_thread": False} if db_url.startswith("sqlite") else {},
    )
    Base.metadata.create_all(bind=engine)
    print("Base de datos inicializada correctamente.")
    print(f"URL: {_masked_url(db_url)}")
    return engine


if __name__ == "__main__":
    init_database()
