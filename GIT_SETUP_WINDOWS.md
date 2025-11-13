# 🚀 Guía: Cómo subir el proyecto a GitHub en Windows

## Opción 1: Instalar Git for Windows (RECOMENDADO)

### Paso 1: Descargar Git for Windows
1. Ve a https://git-scm.com/download/win
2. Descarga el instalador (64-bit)
3. Ejecuta el instalador y sigue los pasos por defecto

### Paso 2: Verificar la instalación
```powershell
git --version
# Debería mostrar: git version 2.x.x
```

---

## Opción 2: Usar PowerShell Core + Git (Alternativa)

Si tienes PowerShell 7+, puedes usar:
```powershell
winget install Git.Git
```

---

## Paso a Paso: Subir a GitHub

### 1. Abrir PowerShell en la carpeta del proyecto
```powershell
cd "c:\Users\PEEGS0000096\Documents\python\ai-ba-assistant"
```

### 2. Configurar Git (primera vez)
```powershell
git config --global user.name "Tu Nombre"
git config --global user.email "tu.email@ejemplo.com"
```

### 3. Inicializar el repositorio
```powershell
git init
```

### 4. Agregar todos los archivos
```powershell
git add .
```

### 5. Crear el primer commit
```powershell
git commit -m "Initial commit: AI Business Analyst Assistant - Complete implementation"
```

### 6. Agregar el repositorio remoto
```powershell
git remote add origin https://github.com/Fabian1808/IA-BA-Assistant.git
```

### 7. Subir el código
```powershell
git push -u origin main
```

**Nota:** Si tu rama principal es `master` en lugar de `main`, usa:
```powershell
git push -u origin master
```

---

## ¿Qué hacer si ya existe un repositorio remoto?

Si ya tienes contenido en GitHub, primero trae los cambios remotos:

```powershell
git pull origin main --allow-unrelated-histories
git push -u origin main
```

---

## Archivos que se subirán

✅ **Backend** (8 módulos Python)
- `backend/main.py` - API FastAPI
- `backend/auth.py` - Autenticación JWT
- `backend/models.py` - Modelos SQLAlchemy
- `backend/data_profiler.py` - Análisis de datos
- `backend/etl_planner.py` - Planificador ETL
- `backend/etl_core.py` - Motor de ETL con Polars
- `backend/analysis_planner.py` - Planificador de análisis
- `backend/rag_engine.py` - RAG + RLHF

✅ **Frontend** (Streamlit)
- `frontend/app.py` - Interfaz Streamlit

✅ **Infraestructura**
- `docker-compose.yml` - Orquestación Docker
- `Dockerfile.backend` - Contenedor backend
- `Dockerfile.frontend` - Contenedor frontend
- `requirements.txt` - Dependencias Python

✅ **Scripts de utilidad**
- `init_db.py` - Inicialización de BD
- `setup.py` - Setup del proyecto
- `test_integration.py` - Tests de integración
- `generate_example_data.py` - Datos de ejemplo
- `check_dependencies.py` - Verificación de librerías
- `install_dependencies.py` - Instalación automática

✅ **Documentación** (7 archivos)
- `README.md` - Overview completo
- `ARCHITECTURE.md` - Diseño técnico detallado
- `QUICKSTART.md` - Guía de inicio rápido
- `DATA_MODELS.md` - Ejemplos de API
- `PROJECT_SUMMARY.md` - Resumen ejecutivo
- `CONTRIBUTING.md` - Guía de contribución
- `EXPLICACION_PROYECTO.md` - Explicación detallada

---

## Verificar que todo está bien

Después de hacer push, verifica en GitHub:

```
https://github.com/Fabian1808/IA-BA-Assistant
```

Deberías ver:
- ✅ Todos los archivos del proyecto
- ✅ Historial de commits
- ✅ README.md visible en la página principal
- ✅ Carpetas `backend` y `frontend`

---

## Comandos útiles para Git

```powershell
# Ver estado actual
git status

# Ver historial de commits
git log --oneline

# Ver cambios pendientes
git diff

# Descartar cambios locales
git checkout .

# Eliminar cambios locales de un archivo
git checkout -- archivo.txt

# Ver archivos rastreados
git ls-files
```

---

## Solución de problemas

### ❌ "fatal: Not a git repository"
```powershell
git init
```

### ❌ "fatal: 'origin' does not appear to be a 'git' repository"
```powershell
git remote add origin https://github.com/Fabian1808/IA-BA-Assistant.git
```

### ❌ "Permission denied (publickey)"
Necesitas configurar SSH en GitHub o usar HTTPS con token:
```powershell
git remote set-url origin https://github.com/Fabian1808/IA-BA-Assistant.git
```

### ❌ "Updates were rejected because the remote contains work"
```powershell
git pull origin main --allow-unrelated-histories
git push -u origin main
```

---

## Próximos pasos

Una vez que hayas subido el código:

1. ✅ Verifica que todo esté en GitHub
2. ✅ Actualiza la descripción del repositorio
3. ✅ Agrega topics: `python`, `fastapi`, `ai`, `etl`, `polars`
4. ✅ Invita colaboradores si es necesario
5. ✅ Activa GitHub Actions para CI/CD (opcional)

¡Listo! 🚀
