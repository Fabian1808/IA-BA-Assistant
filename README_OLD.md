# AI Business Analyst Assistant (AI-BA)

Un sistema multi-usuario de Data Engineering con IA que actúa como un asistente de análisis de negocio. Combina ETL automático con análisis conversacional RAG.

## Características Principales

### Fase 1: Motor ETL Perfecto
- **Autenticación Multi-Tenant**: JWT + PostgreSQL
- **Perfilado Inteligente**: Análisis automático con detección de lenguaje
- **Generación de Planes ETL**: IA genera planes JSON de transformación
- **Ejecución Ultra-Rápida**: Polars + Parquet
- **RLHF de ETL**: El usuario corrige planes y se aprenden versiones mejoradas

### Fase 2: Asistente Interactivo
- **Prompt-a-Dashboard**: Genera visualizaciones dinámicas a partir de prompts
- **RAG Grounded**: Respuestas basadas en datos reales
- **RLHF de Análisis**: Feedback 👍/👎 mejora respuestas futuras

## Arquitectura Tecnológica

```
┌─────────────────┐
│   Streamlit     │  (Frontend - UI)
└────────┬────────┘
         │
┌────────▼────────────────────────┐
│      FastAPI Backend             │
│ (Auth, API, Orquestación)        │
├──────────────────────────────────┤
│ Polars (ETL Ultra-Rápido)        │
│ Parquet (Almacenamiento)         │
│ PostgreSQL (Metadata + Feedback) │
└──────────────────────────────────┘
```

## Instalación

### Prerequisitos
- Python 3.9+
- PostgreSQL 12+
- Git

### Setup Local

1. **Clonar repositorio**
   ```bash
   git clone <repo-url>
   cd ai-ba-assistant
   ```

2. **Crear virtualenv**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   ```bash
   cp .env.example .env
   # Editar .env con tus valores
   ```

5. **Inicializar base de datos**
   ```bash
   cd backend
   python init_db.py
   ```

6. **Iniciar Backend**
   ```bash
   cd backend
   python main.py
   # O con uvicorn
   uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```

7. **Iniciar Frontend (en otra terminal)**
   ```bash
   streamlit run frontend/app.py
   # Acceder a http://localhost:8501
   ```

## Flujo de Uso

### Fase 1: ETL
1. Usuario se registra y crea proyecto
2. Sube archivo CSV/Excel
3. Sistema perfiensa datos y genera Plan ETL (v1)
4. Usuario visualiza y corrige plan → Plan v2 (aprendizaje)
5. Sistema ejecuta plan y guarda datos limpios en Parquet

### Fase 2: Análisis
1. Usuario escribe prompt: "Muéstrame ventas por región"
2. Sistema genera Plan JSON de consultas
3. Backend ejecuta con Polars, frontend renderiza dashboard
4. Usuario pregunta: "¿Por qué bajaron ventas en el Norte?"
5. Sistema ejecuta queries, augmenta contexto, responde
6. Usuario da feedback (👍/👎) → Sistema aprende

## Estructura de Carpetas

```
ai-ba-assistant/
├── backend/
│   ├── main.py              # FastAPI app + endpoints
│   ├── models.py            # SQLAlchemy models
│   ├── auth.py              # JWT + login
│   ├── data_profiler.py     # Profile datos
│   ├── etl_planner.py       # Generar plans ETL
│   ├── etl_core.py          # Ejecutar planes (Polars)
│   ├── analysis_planner.py  # Generar plans análisis
│   ├── rag_engine.py        # RAG + respuestas
│   ├── init_db.py           # Inicializar BD
│   ├── uploads/             # Archivos crudos
│   └── processed_data/      # Parquets limpios
├── frontend/
│   └── app.py               # Streamlit UI
├── requirements.txt
├── .env.example
└── README.md
```

## API Endpoints

### Autenticación
- `POST /register` - Crear usuario
- `POST /login` - Obtener JWT token

### Proyectos
- `POST /projects` - Crear proyecto
- `GET /projects` - Listar proyectos

### Datos
- `POST /upload_file` - Subir archivo
- `GET /profile/{file_id}` - Perfil de datos

### ETL
- `POST /etl_plan` - Generar plan ETL
- `PUT /etl_plan/{plan_id}` - Actualizar plan (feedback)
- `POST /execute_etl` - Ejecutar plan

### Análisis (Fase 2)
- `POST /analysis_plan` - Generar plan análisis
- `POST /analysis` - Ejecutar análisis (RAG)
- `POST /feedback_analysis` - Enviar feedback

## Desarrollo

Ver `backend/` y `frontend/` para detalles de módulos específicos.

## Licencia

MIT
