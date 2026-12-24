"""Asegura que la documentación y el código activo no mantengan claims falsos."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_FILES = [
    ROOT / "README.md",
    ROOT / "ARCHITECTURE.md",
    ROOT / "QUICKSTART.md",
    ROOT / "frontend" / "app.py",
    *sorted((ROOT / "backend").glob("*.py")),
]
FORBIDDEN = [
    r"\bRLHF\b",
    r"\bRAG\b",
    r"70\s*%\s*del trabajo",
    r"aprendizaje por refuerzo",
    r"grounded responses",
]


def test_sin_claims_de_ia_no_implementada():
    problemas = []
    for path in ACTIVE_FILES:
        text = path.read_text(encoding="utf-8")
        for pattern in FORBIDDEN:
            if re.search(pattern, text, flags=re.IGNORECASE):
                problemas.append(f"{path.relative_to(ROOT)} contiene {pattern!r}")
    assert not problemas, "\n".join(problemas)


def test_clave_secreta_sin_default_insegura():
    auth = (ROOT / "backend" / "auth.py").read_text(encoding="utf-8")
    assert "your-secret-key" not in auth
    assert "RuntimeError" in auth
