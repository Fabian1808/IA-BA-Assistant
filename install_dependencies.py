#!/usr/bin/env python3
"""Instala las dependencias del proyecto desde requirements.txt."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    requirements = ROOT / "requirements.txt"
    print("Instalando dependencias...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", str(requirements)]
    )
    if result.returncode != 0:
        print("La instalación falló. Revisa el mensaje anterior.")
        return result.returncode
    print("\nDependencias instaladas. Siguientes pasos:")
    print("  1. Copia .env.example a .env y genera un SECRET_KEY.")
    print("  2. cd backend && python main.py")
    print("  3. streamlit run frontend/app.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
