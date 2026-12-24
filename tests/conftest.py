"""Configuración común de pytest: base SQLite temporal y cliente FastAPI."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT))

TMP = Path(tempfile.mkdtemp(prefix="etl-assistant-tests-"))
os.environ["DATABASE_URL"] = f"sqlite:///{TMP / 'test.db'}"
os.environ["SECRET_KEY"] = "clave-de-prueba-con-mas-de-32-caracteres-123456"
os.environ["UPLOAD_FOLDER"] = str(TMP / "uploads")
os.environ["PROCESSED_DATA_FOLDER"] = str(TMP / "processed")
os.environ["CORS_ORIGINS"] = "http://localhost:8501"
os.environ["MAX_UPLOAD_MB"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402


@pytest.fixture(scope="session")
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def tmp_storage() -> Path:
    return TMP
