# 🤖 IA Business Analyst Assistant

> **Sistema inteligente de análisis empresarial con IA - ETL automático + análisis interactivo + aprendizaje continuo (RLHF)**

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/fastapi-0.104%2B-green)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.51%2B-red)](https://streamlit.io/)
[![Polars](https://img.shields.io/badge/polars-ultra--fast-orange)](https://www.pola-rs.com/)
[![PostgreSQL](https://img.shields.io/badge/postgresql-12%2B-336791)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/docker-ready-2496ED?logo=docker)](https://www.docker.com/)
[![License MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

---

## 📌 ¿Qué es esto?

**IA Business Analyst Assistant** es un sistema integrado que **automatiza el 70% del trabajo** de un analista de datos en 3 pasos:

### 🎯 El Problema
Los analistas de datos dedican la mayoría del tiempo a:
- ❌ Limpiar datos sucios (espacios, tipos inconsistentes)
- ❌ Detectar y corregir errores
- ❌ Formatear fechas inconsistentes
- ❌ Eliminar duplicados
- ❌ Escribir queries repetitivas

### ✅ La Solución

1. **Sube tu CSV/Excel**
2. **IA perfila automáticamente** tus datos
3. **IA genera plan ETL** (sin código manual)
4. **Sistema ejecuta** transformaciones ultra-rápido
5. **Haz preguntas** sobre tus datos
6. **IA responde** con análisis automáticos

---

## 🚀 Inicio en 5 minutos

### Opción 1️⃣: Instalación Manual (Windows/Linux/Mac)

```bash
# 1. Clonar
git clone https://github.com/Fabian1808/IA-BA-Assistant.git
cd IA-BA-Assistant

# 2. Entorno virtual
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate # Linux/Mac

# 3. Instalar (automático)
python install_dependencies.py

# 4. Inicializar BD
cd backend && python init_db.py && cd ..

# 5. Backend (Terminal 1)
cd backend && python main.py
# → http://localhost:8000

# 6. Frontend (Terminal 2)
cd frontend && streamlit run app.py
# → http://localhost:8501
```

### Opción 2️⃣: Docker (Producción)

```bash
git clone https://github.com/Fabian1808/IA-BA-Assistant.git
cd IA-BA-Assistant

# Copiar config
cp .env.example .env

# Levantar
docker-compose up -d
```

---

## 🎯 Características

### ✅ ETL Automático
- **Detección automática** de tipos de datos
- **Generación IA** de planes de transformación
- **Ejecución ultra-rápida** con Polars
- **Almacenamiento eficiente** en Parquet

### ✅ Análisis Inteligente
- **Preguntas en lenguaje natural** → Queries automáticas
- **Dashboards dinámicos** generados automáticamente
- **RAG (Retrieval-Augmented Generation)** para respuestas precisas
- **Respuestas grounded** (solo datos reales, sin alucinaciones)

### ✅ Aprendizaje Continuo
- **RLHF (Reinforcement Learning from Human Feedback)**
- Tu feedback (✅/❌) mejora respuestas futuras
- El sistema aprende de tus correcciones

### ✅ Seguridad & Multi-Tenancia
- **Autenticación JWT** para cada usuario
- **Aislamiento de datos** por usuario
- **Hash bcrypt** para contraseñas
- **PostgreSQL** para metadata segura

---

## 📊 Flujo Completo de Uso

```mermaid
graph TD
    A["📁 Sube CSV/Excel"] --> B["🔍 Sistema perfila datos"]
    B --> C["🤖 IA genera Plan ETL"]
    C --> D["✏️ Usuario revisa/edita plan"]
    D --> E["⚡ Polars ejecuta transformaciones"]
    E --> F["💾 Datos limpios en Parquet"]
    F --> G["❓ Usuario pregunta sobre datos"]
    G --> H["🧠 IA genera Polars query"]
    H --> I["📈 Resultado + visualización"]
    I --> J["👍/👎 Usuario da feedback"]
    J --> K["📚 Sistema aprende"]
    K --> G
```

---

## 🏗️ Arquitectura

```
┌──────────────────────────────────────────┐
│         STREAMLIT FRONTEND               │
│  • Registro / Login                      │
│  • Gestión de Proyectos                  │
│  • Upload de datos                       │
│  • Visualización ETL plans               │
│  • Chat interactivo                      │
└─────────────────┬────────────────────────┘
                  │ HTTP REST
      ┌───────────▼──────────────┐
      │   FASTAPI BACKEND        │
      │  (13 endpoints)          │
      ├──────────────────────────┤
      │ 🔐 Auth (JWT tokens)     │
      │ 📊 Data Profiler         │
      │ 🛠️  ETL Planner          │
      │ ⚡ ETL Core (Polars)     │
      │ 🧠 Analysis Planner      │
      │ 🔍 RAG Engine            │
      └───────────┬──────────────┘
                  │
      ┌───────────┴────────────────┐
      │                            │
  ┌───▼──────────┐        ┌───────▼──────┐
  │ PostgreSQL   │        │ Parquet      │
  │ (Metadata)   │        │ (Data Lake)  │
  │              │        │              │
  │ • Users      │        │ • Processed  │
  │ • Projects   │        │   datasets   │
  │ • ETL plans  │        │ • Cached     │
  │ • Feedback   │        │   results    │
  └──────────────┘        └──────────────┘
```

---

## 📁 Estructura del Proyecto

```
IA-BA-Assistant/
│
├── 📄 README.md                      ← Estás aquí
├── 📄 QUICKSTART.md                  ← 5 minutos para empezar
├── 📄 ARCHITECTURE.md                ← Diseño técnico (1000+ líneas)
├── 📄 EXPLICACION_PROYECTO.md        ← Explicación didáctica
├── 📄 DATA_MODELS.md                 ← Ejemplos API
├── 📄 GIT_SETUP_WINDOWS.md          ← Guía Git Windows
├── 📄 CONTRIBUTING.md                ← Cómo contribuir
│
├── 📄 requirements.txt               ← Dependencias
├── 📄 docker-compose.yml             ← Orquestación Docker
├── 📄 .env.example                   ← Variables entorno
│
├── 📂 backend/                       ← FastAPI
│   ├── main.py                       ← API principal (13 endpoints)
│   ├── auth.py                       ← Autenticación JWT
│   ├── models.py                     ← BD (6 tablas)
│   ├── data_profiler.py              ← Análisis automático
│   ├── etl_planner.py                ← Generador planes ETL
│   ├── etl_core.py                   ← Ejecución (Polars)
│   ├── analysis_planner.py           ← Generador análisis
│   ├── rag_engine.py                 ← Chat inteligente
│   ├── init_db.py                    ← Setup BD
│   └── uploads/                      ← Archivos crudos
│
├── 📂 frontend/                      ← Streamlit
│   └── app.py                        ← UI interactiva
│
├── 📂 scripts/                       ← Herramientas
│   ├── install_dependencies.py       ← Instalación automática
│   ├── check_dependencies.py         ← Verificación librerías
│   ├── test_integration.py           ← Tests E2E
│   └── generate_example_data.py      ← Datos demo
│
└── 📂 docs/                          ← Documentación adicional
```

---

## 🔑 APIs Principales

### 🔐 Autenticación
```bash
# Registrarse
POST /register
{
  "email": "usuario@empresa.com",
  "password": "segura123"
}

# Login
POST /login
{
  "email": "usuario@empresa.com",
  "password": "segura123"
}
→ {"access_token": "eyJhbGc..."}
```

### 📊 Datos
```bash
# Subir archivo
POST /upload_file
  file: ventas.csv
  project_id: 123

# Perfil automático
GET /data_profile/file_123
→ {
    "columns": {
      "fecha": {type: "datetime", null_pct: 2},
      "monto": {type: "float", min: 10.5, max: 50000}
    }
  }
```

### 🛠️ ETL
```bash
# Generar plan ETL
POST /etl_plan/generate
  file_id: 123

# Ejecutar
POST /etl_plan/123/execute
→ {status: "completed", rows_processed: 5000}
```

### 🔍 Análisis
```bash
# Hacer pregunta
POST /analysis_question
{
  "question": "¿Cuál fue el cliente con mayor gasto?",
  "plan_id": 456
}
→ {
    "answer": "Acme Corp con $150,000 en Q1",
    "query": "...",
    "data": [...]
  }
```

**Documentación interactiva**: http://localhost:8000/docs (Swagger UI)

---

## 🛠️ Tecnologías

| Capa | Tecnología | Versión |
|------|-----------|---------|
| **Frontend** | Streamlit | 1.51+ |
| **Backend** | FastAPI | 0.104+ |
| **ORM** | SQLAlchemy | 2.0+ |
| **Auth** | python-jose + bcrypt | 3.5+ |
| **ETL** | Polars | 0.20+ |
| **DB** | PostgreSQL | 12+ |
| **Storage** | Parquet | pyarrow 21+ |
| **Containerización** | Docker | Latest |
| **Runtime** | Python | 3.9+ |

---

## 📈 Ejemplo: Análisis de Ventas

### Input: `ventas.csv` (5000 filas)
```csv
fecha,cliente,monto,región
01/01/2024,Acme Corp,$1,500.50,LATAM
01/02/2024, TechSoft Inc ,1800.99,LATAM
```

### ✨ Sistema automáticamente:

1. **Perfila** datos
   - Detecta tipo datetime (formato inconsistente)
   - Detecta monto como float (con "$" en algunos)

2. **Genera plan ETL**
   - Unificar fechas a ISO 8601
   - Convertir monto a numérico
   - Eliminar espacios en cliente

3. **Ejecuta** con Polars (100x más rápido)
   - Procesa 5000 filas en < 1 segundo
   - Guarda en Parquet (10MB → 2MB comprimido)

4. **Usuario pregunta**: "¿Cuál cliente gastó más?"
   - IA genera query automática
   - Retorna respuesta con datos

### Output: Datos limpios y análisis automáticos ✅

---

## 🔧 Instalación Detallada

### Prerequisitos
- Python 3.9+ ([Descargar](https://www.python.org/downloads/))
- PostgreSQL 12+ ([Descargar](https://www.postgresql.org/download/))
- Git ([Descargar para Windows](https://git-scm.com/download/win))

### Paso a Paso

**1. Clonar repositorio**
```bash
git clone https://github.com/Fabian1808/IA-BA-Assistant.git
cd IA-BA-Assistant
```

**2. Crear entorno virtual** (aísla dependencias)
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

**3. Instalar dependencias** (automático)
```bash
python install_dependencies.py
```

**4. Configurar variables de entorno**
```bash
cp .env.example .env

# Editar .env con tus valores:
# DATABASE_URL=postgresql://usuario:contraseña@localhost/ai_ba_db
# SECRET_KEY=tu-clave-secreta-aquí
# ALGORITHM=HS256
```

**5. Inicializar base de datos**
```bash
cd backend
python init_db.py
# Crea 6 tablas automáticamente
```

**6. Iniciar backend** (Terminal 1)
```bash
# Desde carpeta backend
python main.py

# O con uvicorn manualmente:
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Debería ver:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**7. Iniciar frontend** (Terminal 2)
```bash
cd frontend
streamlit run app.py

# Debería abrir automáticamente:
# http://localhost:8501
```

✅ **¡Sistema corriendo!**

---

## 🐳 Despliegue con Docker (Producción)

```bash
# 1. Clonar
git clone https://github.com/Fabian1808/IA-BA-Assistant.git
cd IA-BA-Assistant

# 2. Configurar
cp .env.example .env
# Editar .env si es necesario

# 3. Levantar (todo en contenedores)
docker-compose up -d

# 4. Verificar
docker-compose ps
# Debería mostrar 3 containers:
# - postgres (BD)
# - backend (FastAPI)
# - frontend (Streamlit)

# 5. Acceder
# Backend: http://localhost:8000
# Frontend: http://localhost:8501

# 6. Detener
docker-compose down
```

---

## 📝 Ejemplos de Uso

### 1️⃣ Registrarse
```bash
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "tu@empresa.com",
    "password": "segura123"
  }'
```

### 2️⃣ Crear Proyecto
```bash
curl -X POST http://localhost:8000/projects \
  -H "Authorization: Bearer TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Análisis Q4 2024",
    "description": "Ventas y gastos"
  }'
```

### 3️⃣ Subir Archivo
```bash
curl -X POST http://localhost:8000/upload_file \
  -H "Authorization: Bearer TOKEN_AQUI" \
  -F "project_id=123" \
  -F "file=@ventas.csv"
```

Más ejemplos en [DATA_MODELS.md](DATA_MODELS.md)

---

## 🧪 Testing

```bash
# Tests de integración
python test_integration.py

# Generar datos de ejemplo
python generate_example_data.py

# Verificar dependencias
python check_dependencies.py
```

---

## 📚 Documentación Completa

| Documento | Contenido |
|-----------|-----------|
| **[QUICKSTART.md](QUICKSTART.md)** | 5 minutos: guía paso a paso |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | Diseño técnico (1000+ líneas) |
| **[EXPLICACION_PROYECTO.md](EXPLICACION_PROYECTO.md)** | Explicación didáctica de cada módulo |
| **[DATA_MODELS.md](DATA_MODELS.md)** | Ejemplos de API (copy-paste) |
| **[GIT_SETUP_WINDOWS.md](GIT_SETUP_WINDOWS.md)** | Guía Git Windows |

---

## 🤝 Contribuir

¿Quieres mejorar? Mira [CONTRIBUTING.md](CONTRIBUTING.md)

### Áreas de mejora
- [ ] Más transformaciones ETL
- [ ] Streaming de datos
- [ ] Integración Salesforce/HubSpot
- [ ] Dashboard avanzado
- [ ] ML predictions
- [ ] Tests adicionales

---

## 🎓 Aprendizaje

Este proyecto es excelente para aprender:
- ✅ Arquitecturas multi-tenant con JWT
- ✅ FastAPI + SQLAlchemy
- ✅ Streamlit para UI
- ✅ ETL pipelines con Polars
- ✅ RAG + RLHF loops
- ✅ Docker deployment

---

## ❓ FAQ

**P: ¿Necesito PostgreSQL instalado localmente?**
R: No si usas Docker. Con `docker-compose up`, todo se levanta automáticamente.

**P: ¿Funciona en Windows?**
R: Sí. Ver [GIT_SETUP_WINDOWS.md](GIT_SETUP_WINDOWS.md) para instrucciones específicas.

**P: ¿Puedo cambiar la base de datos?**
R: Sí. SQLAlchemy soporta MySQL, SQLite, etc. Edita `DATABASE_URL` en `.env`.

**P: ¿Dónde se guardan los datos?**
R: Archivos procesados en Parquet (carpeta `processed_data/`), metadata en PostgreSQL.

---

## 📞 Soporte

- 📧 **Issues**: https://github.com/Fabian1808/IA-BA-Assistant/issues
- 💬 **Discussions**: https://github.com/Fabian1808/IA-BA-Assistant/discussions

---

## 📄 Licencia

MIT - Libre para uso personal y comercial. Ver [LICENSE](LICENSE).

---

## 🌟 Créditos

Creado con ❤️ para simplificar el análisis de datos empresariales.

**Tecnologías clave**:
- [Polars](https://www.pola-rs.com/) - ETL ultra-rápido
- [FastAPI](https://fastapi.tiangolo.com/) - API moderno
- [Streamlit](https://streamlit.io/) - Data apps rápidas
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM Python

---

## 🚀 Roadmap Futuro

### v1.1 (Próximo mes)
- [ ] GPT-4 integration para mejor análisis
- [ ] Soporte JSON/Parquet
- [ ] Export Excel avanzado

### v1.2
- [ ] ML predictions
- [ ] Alertas automáticas
- [ ] BI tools integration

### v2.0
- [ ] GUI drag-drop para ETL
- [ ] Colaboración real-time
- [ ] Data versioning (Git-like)

---

**¿Listo para automatizar tu análisis de datos? 🚀**

[⭐ Dale una estrella en GitHub](https://github.com/Fabian1808/IA-BA-Assistant)
