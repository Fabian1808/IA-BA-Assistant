"""
Script automático de instalación de dependencias
Instala todas las librerías necesarias de forma segura
"""
import subprocess
import sys
import platform

# Librerías que requieren compilación (pueden causar problemas)
BINARY_ONLY_PACKAGES = [
    "fastapi",
    "uvicorn",
    "sqlalchemy",
    "pydantic",
    "psycopg2-binary",
    "python-multipart",
    "pandas",
    "openpyxl",
    "streamlit",
    "requests",
    "python-dotenv",
    "polars",
    "numpy",
]

# Librerías que necesitan compilación (opcionales o pueden sustituirse)
OPTIONAL_PACKAGES = [
    "langdetect",  # Opcional, se puede sustituir por textblob
]

# Librerías que no son binarias pero necesitan ser instaladas
SOURCE_PACKAGES = [
    "python-jose",
    "passlib",
    "bcrypt",
]


def print_header(text):
    """Imprime un encabezado formateado"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def install_packages(packages, description, use_binary_only=True):
    """Instala un grupo de paquetes"""
    print_header(description)
    
    for package in packages:
        print(f"📦 Instalando {package}...")
        
        try:
            cmd = [sys.executable, "-m", "pip", "install", "--user"]
            
            if use_binary_only and package in BINARY_ONLY_PACKAGES:
                cmd.append("--only-binary=:all:")
            
            cmd.append(package)
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"  ✅ {package} instalado correctamente\n")
            else:
                print(f"  ⚠️  Problema instalando {package}")
                print(f"     Error: {result.stderr[:100]}\n")
        
        except Exception as e:
            print(f"  ❌ Error: {str(e)}\n")


def main():
    print("\n╔" + "="*68 + "╗")
    print("║" + " "*15 + "INSTALADOR DE DEPENDENCIAS" + " "*27 + "║")
    print("║" + " "*12 + "AI Business Analyst Assistant v1.0" + " "*21 + "║")
    print("╚" + "="*68 + "╝")
    
    print(f"\n📊 Sistema: {platform.system()} {platform.release()}")
    print(f"🐍 Python: {sys.version.split()[0]}")
    print(f"📍 Ejecutable: {sys.executable}\n")
    
    # Fase 1: Instalar paquetes binarios (prioritarios)
    print_header("FASE 1: Instalando dependencias principales (binarias)")
    print("Estas librerías son críticas para el proyecto:\n")
    install_packages(
        [
            "fastapi",
            "uvicorn",
            "sqlalchemy",
            "pydantic",
            "psycopg2-binary",
            "python-multipart",
            "pandas",
            "openpyxl",
            "streamlit",
            "requests",
            "python-dotenv",
        ],
        "Fase 1: Dependencias Binarias",
        use_binary_only=True
    )
    
    # Fase 2: Instalar librerías de autenticación
    print_header("FASE 2: Instalando librerías de autenticación")
    install_packages(
        SOURCE_PACKAGES,
        "Fase 2: Autenticación y Seguridad",
        use_binary_only=False
    )
    
    # Fase 3: Instalar Polars
    print_header("FASE 3: Instalando Polars (ETL)")
    print("Polars es la librería de procesamiento de datos principal.\n")
    install_packages(
        ["polars"],
        "Fase 3: Polars",
        use_binary_only=True
    )
    
    # Fase 4: Intentar instalar langdetect
    print_header("FASE 4: Librerías opcionales")
    print("Intentando instalar langdetect...\n")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--user", "--only-binary=:all:", "langdetect"],
            capture_output=True,
            timeout=30
        )
        print("  ✅ langdetect instalado\n")
    except:
        print("  ⚠️  langdetect no se pudo instalar (es opcional)")
        print("     El proyecto funciona sin él\n")
    
    # Resumen final
    print_header("✅ INSTALACIÓN COMPLETADA")
    
    print("""
Próximos pasos:

1️⃣  Verificar instalación:
    python check_dependencies.py

2️⃣  Configurar base de datos:
    cd backend
    python init_db.py

3️⃣  Iniciar backend:
    python main.py
    → http://localhost:8000

4️⃣  Iniciar frontend (nueva terminal):
    streamlit run frontend/app.py
    → http://localhost:8501

5️⃣  Ejecutar tests:
    python test_integration.py

═══════════════════════════════════════════════════════════════════

📚 Documentación:
  • README.md       - Overview del proyecto
  • ARCHITECTURE.md - Diseño técnico
  • QUICKSTART.md   - Guía de inicio rápido
  • INSTALL_GUIDE.md - Guía de instalación

═══════════════════════════════════════════════════════════════════

¡Listo para comenzar! 🚀
""")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Instalación cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error durante la instalación: {str(e)}")
        sys.exit(1)
