#!/usr/bin/env python3
"""
Script para subir el proyecto a GitHub
Requiere: git instalado en el sistema
"""
import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description):
    """Ejecuta un comando y muestra el resultado"""
    print(f"\n📦 {description}...")
    print(f"   Comando: {cmd}\n")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ {description} - OK")
        if result.stdout:
            print(result.stdout[:200])
        return True
    else:
        print(f"❌ {description} - ERROR")
        print(f"Error: {result.stderr}")
        return False


def main():
    print("\n╔" + "="*68 + "╗")
    print("║" + " "*15 + "PUBLICAR EN GITHUB" + " "*36 + "║")
    print("║" + " "*12 + "AI Business Analyst Assistant v1.0" + " "*21 + "║")
    print("╚" + "="*68 + "╝\n")
    
    # Obtener la ruta del proyecto
    project_path = Path(__file__).parent
    os.chdir(project_path)
    
    print(f"📍 Directorio del proyecto: {project_path}\n")
    
    # Verificar que Git esté instalado
    result = subprocess.run("git --version", shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print("❌ ERROR: Git no está instalado en tu sistema")
        print("\n📥 Descarga e instala Git desde: https://git-scm.com/download/win")
        print("\nAlternativamente, lee GIT_SETUP_WINDOWS.md para instrucciones")
        sys.exit(1)
    
    print(f"✅ {result.stdout.strip()}\n")
    
    # PASO 1: Verificar si es un repositorio Git
    print("="*70)
    result = subprocess.run("git status", shell=True, capture_output=True, text=True)
    
    if "fatal: not a git repository" in result.stderr.lower():
        print("📌 PASO 1: Inicializando repositorio Git...")
        if not run_command("git init", "Inicializar repositorio"):
            sys.exit(1)
    else:
        print("✅ PASO 1: Repositorio Git ya existe")
    
    # PASO 2: Configurar usuario (si no está configurado)
    print("\n" + "="*70)
    print("📌 PASO 2: Configurar usuario de Git...")
    
    user_name = input("   Nombre de usuario: ").strip()
    user_email = input("   Email: ").strip()
    
    if user_name:
        run_command(f'git config user.name "{user_name}"', "Configurar nombre")
    
    if user_email:
        run_command(f'git config user.email "{user_email}"', "Configurar email")
    
    # PASO 3: Agregar todos los archivos
    print("\n" + "="*70)
    if not run_command("git add .", "Agregar archivos al staging"):
        sys.exit(1)
    
    # PASO 4: Crear commit
    print("\n" + "="*70)
    print("📌 PASO 4: Crear commit...")
    commit_message = input("\n   Mensaje de commit (Enter para default): ").strip()
    
    if not commit_message:
        commit_message = "Initial commit: AI Business Analyst Assistant - Complete implementation"
    
    # Escapar caracteres especiales en el mensaje
    commit_message = commit_message.replace('"', '\\"')
    
    if not run_command(f'git commit -m "{commit_message}"', "Crear commit"):
        print("⚠️  Posiblemente no hay cambios para commitear (repo ya actualizado)")
    
    # PASO 5: Configurar URL remota
    print("\n" + "="*70)
    print("📌 PASO 5: Configurar repositorio remoto...")
    
    github_url = "https://github.com/Fabian1808/IA-BA-Assistant.git"
    print(f"   URL: {github_url}\n")
    
    # Verificar si ya existe origin
    result = subprocess.run("git remote get-url origin", shell=True, capture_output=True, text=True)
    
    if result.returncode == 0 and result.stdout.strip():
        print(f"✅ Remote 'origin' ya existe: {result.stdout.strip()}")
    else:
        if not run_command(f'git remote add origin "{github_url}"', "Agregar URL remota"):
            sys.exit(1)
    
    # PASO 6: Configurar rama principal
    print("\n" + "="*70)
    print("📌 PASO 6: Configurar rama principal...")
    
    # Obtener la rama actual
    result = subprocess.run("git rev-parse --abbrev-ref HEAD", shell=True, capture_output=True, text=True)
    current_branch = result.stdout.strip()
    
    print(f"   Rama actual: {current_branch}\n")
    
    # PASO 7: Push a GitHub
    print("="*70)
    print("📌 PASO 7: Subir código a GitHub...\n")
    
    print("⚠️  ATENCIÓN: Es posible que se te pida autenticación:")
    print("   • GitHub Personal Access Token, o")
    print("   • Credenciales de usuario de GitHub\n")
    
    if not run_command(f"git push -u origin {current_branch}", "Push a GitHub"):
        print("\n⚠️  El push falló. Posibles causas:")
        print("   1. Necesitas autenticarte en GitHub")
        print("   2. El repositorio remoto ya tiene contenido incompatible")
        print("\n💡 Solución:")
        print(f'   git pull origin {current_branch} --allow-unrelated-histories')
        print(f'   git push -u origin {current_branch}')
        sys.exit(1)
    
    # ÉXITO
    print("\n" + "="*70)
    print("✅ ¡CÓDIGO SUBIDO EXITOSAMENTE A GITHUB!")
    print("="*70)
    print(f"\n📍 Repositorio: https://github.com/Fabian1808/IA-BA-Assistant")
    print(f"📌 Rama: {current_branch}")
    
    print("""
PRÓXIMOS PASOS EN GITHUB:

1️⃣  Ve a https://github.com/Fabian1808/IA-BA-Assistant
2️⃣  Verifica que ves todos los archivos del proyecto
3️⃣  Opcional: Edita la descripción del repositorio
4️⃣  Opcional: Agrega topics (python, fastapi, ai, etl, polars)
5️⃣  Opcional: Activa GitHub Actions para CI/CD

═══════════════════════════════════════════════════════════════════

📚 ARCHIVOS IMPORTANTES:
  ✅ README.md - Overview completo del proyecto
  ✅ ARCHITECTURE.md - Diseño técnico detallado (1000+ líneas)
  ✅ QUICKSTART.md - Guía de inicio rápido
  ✅ GIT_SETUP_WINDOWS.md - Esta guía

═══════════════════════════════════════════════════════════════════

¡Listo! 🚀 Tu proyecto está en GitHub
""")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Proceso cancelado por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)
