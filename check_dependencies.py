#!/usr/bin/env python3
"""Verifica dependencias y sintaxis de los módulos principales."""
from __future__ import annotations

import importlib
import sys

REQUIRED_PACKAGES = {
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "sqlalchemy": "sqlalchemy",
    "pydantic": "pydantic",
    "email-validator": "email_validator",
    "python-jose": "jose",
    "bcrypt": "bcrypt",
    "python-multipart": "multipart",
    "polars": "polars",
    "langdetect": "langdetect",
    "openpyxl": "openpyxl",
    "streamlit": "streamlit",
    "requests": "requests",
    "python-dotenv": "dotenv",
}


def main() -> int:
    missing = []
    print(f"Python: {sys.version.split()[0]}")
    for package, module in REQUIRED_PACKAGES.items():
        try:
            importlib.import_module(module)
            print(f"OK      {package}")
        except ImportError:
            print(f"FALTA   {package}")
            missing.append(package)
    if missing:
        print("\nInstala las dependencias con: pip install -r requirements.txt")
        return 1
    print("\nTodas las dependencias están instaladas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
