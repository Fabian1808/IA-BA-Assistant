#!/usr/bin/env python3
"""Ayuda a verificar o instalar Git en Windows.

No publica el repositorio ni contiene rutas o credenciales personales.
"""
from __future__ import annotations

import subprocess
import sys
import webbrowser


def print_instructions() -> None:
    print(
        """
GUÍA: INSTALAR GIT EN WINDOWS

1. Descarga Git for Windows desde https://git-scm.com/download/win
2. Ejecuta el instalador y acepta las opciones por defecto.
3. Abre una terminal nueva y verifica: git --version
4. Entra a la carpeta del proyecto y configura tu identidad:
   git config user.name "Tu Nombre"
   git config user.email "tu@email.com"
   git config --global credential.helper manager

Alternativa con winget (PowerShell):
   winget install Git.Git
"""
    )


def main() -> int:
    result = subprocess.run(
        ["git", "--version"], capture_output=True, text=True, check=False
    )
    if result.returncode == 0:
        print(f"Git disponible: {result.stdout.strip()}")
        print("Configura tu identidad con git config user.name y user.email.")
        return 0

    print("Git no está instalado.")
    print("1) Abrir la página de descarga")
    print("2) Ver instrucciones")
    choice = input("Elige 1 o 2: ").strip()
    if choice == "1":
        webbrowser.open("https://git-scm.com/download/win")
        print("Descarga el instalador y vuelve a ejecutar este script.")
    else:
        print_instructions()
    return 1


if __name__ == "__main__":
    sys.exit(main())
