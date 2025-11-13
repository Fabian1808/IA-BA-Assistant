#!/usr/bin/env python3
"""
Script para instalar Git en Windows
"""
import subprocess
import sys
import webbrowser
import time

def print_header():
    print("\n" + "="*70)
    print("  INSTALADOR DE GIT PARA WINDOWS")
    print("  AI Business Analyst Assistant")
    print("="*70 + "\n")

def main():
    print_header()
    
    # Verificar si Git ya está instalado
    result = subprocess.run("git --version", shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Git ya está instalado:")
        print(f"   {result.stdout.strip()}\n")
        return True
    
    print("❌ Git no está instalado\n")
    
    print("OPCIONES DE INSTALACIÓN:\n")
    print("1️⃣  Descargar e instalar manualmente (RECOMENDADO)")
    print("2️⃣  Usar winget (si tienes PowerShell 7+)")
    print("3️⃣  Ver instrucciones detalladas")
    print("4️⃣  Cancelar\n")
    
    choice = input("Elige una opción (1-4): ").strip()
    
    if choice == "1":
        print("\n📥 Abriendo página de desarga de Git...\n")
        webbrowser.open("https://git-scm.com/download/win")
        print("✅ Se abrió la página. Descarga el instalador de 64-bit.")
        print("   Después de instalar, reinicia PowerShell y ejecuta:")
        print("   → python push_to_github.py\n")
        return False
    
    elif choice == "2":
        print("\n⏳ Intentando instalar con winget...\n")
        result = subprocess.run("winget install Git.Git", shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Git instalado correctamente con winget")
            print("   Reinicia PowerShell y ejecuta:")
            print("   → python push_to_github.py\n")
            return True
        else:
            print("❌ No se pudo instalar con winget")
            print("   Intenta la Opción 1 (descarga manual)\n")
            return False
    
    elif choice == "3":
        print_instructions()
        return False
    
    else:
        print("Cancelado.\n")
        return False


def print_instructions():
    print("""
═══════════════════════════════════════════════════════════════════

GUÍA: INSTALAR GIT EN WINDOWS

═══════════════════════════════════════════════════════════════════

PASO 1: Descargar Git for Windows
   → Url: https://git-scm.com/download/win
   → Elige "64-bit Git for Windows Setup"
   → Guarda el archivo (ej: Git-2.46.0-64-bit.exe)

PASO 2: Ejecutar el instalador
   → Haz clic en el archivo descargado
   → Se abrirá un asistente

PASO 3: Configurar instalación
   → Next → Next → Next (aceptar valores por defecto)
   → "Use Git from Windows Command Prompt"
   → Next hasta el final
   → Install
   → Finish

PASO 4: Verificar instalación
   → Abre una nueva PowerShell
   → Escribe: git --version
   → Debería mostrar: git version 2.x.x

PASO 5: Volver a ejecutar nuestro script
   → cd C:\Users\PEEGS0000096\Documents\python\ai-ba-assistant
   → python push_to_github.py

═══════════════════════════════════════════════════════════════════

ALTERNATIVA: winget (PowerShell 7+)
   → Abre PowerShell como administrador
   → Escribe: winget install Git.Git
   → Cuando termine, reinicia PowerShell

═══════════════════════════════════════════════════════════════════
""")


if __name__ == "__main__":
    try:
        success = main()
        if not success:
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)
