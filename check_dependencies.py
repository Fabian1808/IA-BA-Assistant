"""
Verificador de Dependencias - AI-BA Assistant
Comprueba que todas las librerías necesarias estén instaladas
"""
import sys

# Lista de librerías requeridas con sus módulos principales
REQUIRED_PACKAGES = {
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "sqlalchemy": "sqlalchemy",
    "pydantic": "pydantic",
    "python-jose": "jose",
    "passlib": "passlib",
    "bcrypt": "bcrypt",
    "psycopg2": "psycopg2",
    "python-multipart": "multipart",
    "polars": "polars",
    "langdetect": "langdetect",
    "pandas": "pandas",
    "openpyxl": "openpyxl",
    "streamlit": "streamlit",
    "requests": "requests",
    "python-dotenv": "dotenv",
}

def check_dependencies():
    """Verifica que todas las dependencias estén instaladas"""
    print("\n" + "="*60)
    print("🔍 Verificando dependencias del proyecto...")
    print("="*60 + "\n")
    
    missing = []
    installed = []
    
    for package_name, import_name in REQUIRED_PACKAGES.items():
        try:
            __import__(import_name)
            installed.append(package_name)
            print(f"✅ {package_name:<20} - Instalado")
        except ImportError:
            missing.append(package_name)
            print(f"❌ {package_name:<20} - FALTA INSTALAR")
    
    print("\n" + "="*60)
    print(f"✅ Instaladas: {len(installed)}/{len(REQUIRED_PACKAGES)}")
    print("="*60)
    
    if missing:
        print(f"\n⚠️  LIBRERÍAS FALTANTES ({len(missing)}):\n")
        for pkg in missing:
            print(f"  • {pkg}")
        
        print("\n💡 Para instalar las librerías faltantes, ejecuta:\n")
        print(f"  pip install --user {' '.join(missing)}\n")
        return False
    else:
        print("\n🎉 ¡TODAS LAS DEPENDENCIAS INSTALADAS!\n")
        print("El proyecto está listo para ejecutar:\n")
        print("  1. cd backend")
        print("  2. python main.py")
        print("\n  O en otra terminal:")
        print("  streamlit run frontend/app.py\n")
        return True


def print_environment_info():
    """Imprime información del entorno Python"""
    print("\n" + "="*60)
    print("📊 Información del Entorno Python")
    print("="*60)
    print(f"Python Version: {sys.version}")
    print(f"Python Executable: {sys.executable}")
    print("="*60 + "\n")


if __name__ == "__main__":
    print_environment_info()
    success = check_dependencies()
    sys.exit(0 if success else 1)
