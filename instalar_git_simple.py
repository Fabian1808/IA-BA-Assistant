#!/usr/bin/env python3
"""
Script simple para instalar Git
"""
import subprocess
import sys
import webbrowser

print("\n" + "="*70)
print("  INSTALADOR DE GIT PARA WINDOWS")
print("="*70 + "\n")

# Verificar si Git está instalado
result = subprocess.run("git --version", shell=True, capture_output=True, text=True)

if result.returncode == 0:
    print("✅ Git ya está instalado:")
    print(f"   {result.stdout.strip()}\n")
    sys.exit(0)

print("❌ Git no está instalado\n")
print("INSTALANDO GIT...\n")

# Intentar con winget
print("Intentando instalar con winget...")
result = subprocess.run("winget install Git.Git -e", shell=True, capture_output=True, text=True)

if result.returncode == 0:
    print("✅ Git instalado correctamente!")
    print("\nReinicia PowerShell y ejecuta:")
    print("→ python push_to_github.py\n")
    sys.exit(0)

print("⚠️  No se pudo instalar con winget\n")
print("ABRIENDO PÁGINA DE DESCARGA...")
webbrowser.open("https://git-scm.com/download/win")
print("\n1. Se abrió la página de descarga")
print("2. Descarga Git para Windows (64-bit)")
print("3. Ejecuta el instalador")
print("4. Reinicia PowerShell")
print("5. Ejecuta: python push_to_github.py\n")
