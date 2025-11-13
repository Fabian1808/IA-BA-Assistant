# AI-BA Assistant - Architecture & Design Document

## Overview

**AI Business Analyst Assistant (AI-BA)** es un sistema multi-usuario de Data Engineering con IA que actúa como un asistente inteligente de análisis de negocios.

El sistema se divide en dos fases:

- **Fase 1**: Motor ETL Perfecto - Limpieza y transformación automática de datos
- **Fase 2**: Asistente Interactivo - Análisis dinámico y respuestas grounded

## Principios Fundamentales

### 1. Ultra-Veloz (Listo para Livestreaming)
- **Polars** en lugar de Pandas para paralelismo nativo
- **Parquet** para almacenamiento columnar eficiente
- Procesamiento en streaming cuando sea posible
- Caching de metadata

### 2. Seguridad y Aislamiento Multi-Tenant
- **JWT Authentication** para autenticación stateless
- **user_id isolation** en todas las queries
- Cada usuario solo ve sus proyectos, archivos y resultados
- Password hashing con bcrypt

### 3. Ligero y Metadata-Driven
- El LLM (IA) NO procesa millones de filas crudas
- Analiza solo el **Perfil de Metadata**:
  - Esquemas, tipos de datos
  - Muestras de valores únicos
  - Lenguaje detectado
  - Errores potenciales
- Genera **Planes JSON** que el backend ejecuta

### 4. Aprendizaje por Refuerzo (RLHF) Dual

#### RLHF de ETL
- Usuario corrige plan de limpieza (v1 → v2)
- Versión corregida se marca como "activa"
- Futuros archivos similares usan automáticamente la v2

#### RLHF de Análisis
- Usuario da feedback (👍/👎) a respuestas
- Correcciones se guardan en BD
- Se usan como ejemplos few-shot para perfeccionar futuras respuestas

## Arquitectura Técnica

```
┌─────────────────────────────────────────────┐
│     Streamlit Frontend (UI/UX)              │
│  - Login/Registro                           │
│  - Carga de archivos                        │
│  - Visualización de planes                  │
│  - Dashboard dinámico                       │
│  - Chat RAG con feedback                    │
└──────────────┬──────────────────────────────┘
               │
               │ HTTP/REST
               │
┌──────────────▼──────────────────────────────┐
│        FastAPI Backend (API)                │
│                                             │
│  Endpoints:                                 │
│  - /register, /login (JWT)                  │
│  - /projects (CRUD)                         │
│  - /upload_file (Almacenamiento)            │
│  - /etl_plan (Generate, Execute, Update)    │
│  - /analysis_plan (Queries + Dashboard)     │
│  - /analysis (RAG + Respuestas)             │
│  - /feedback_analysis (RLHF)                │
└──────────────┬──────────────────────────────┘
               │
    ┌──────────┴──────────────┬────────────┐
    │                         │            │
    ▼                         ▼            ▼
┌──────────┐      ┌──────────────┐  ┌──────────┐
│ Polars   │      │ PostgreSQL   │  │ Parquet  │
│ (ETL)    │      │ (Metadata)   │  │(Storage) │
└──────────┘      └──────────────┘  └──────────┘
```

## Fase 1: Motor ETL Perfecto

### Flujo Completo

```
1. UPLOAD
   Upload archivo CSV/Excel
   └─> Guardar en: uploads/<user_id>/<project_id>/

2. PROFILE
   Analizar estructura y calidad
   └─> Generar perfil JSON con:
       - column_names_original
       - column_types_inferred
       - missing_values_pct
       - unique_values_sample
       - language_detected
       - potential_errors_detected

3. PLAN (IA)
   IA analiza perfil y genera plan
   └─> Plan JSON con:
       - column_mapping (semántico)
       - steps (acciones de transformación)

4. FEEDBACK (Usuario)
   Usuario revisa y corrige plan
   └─> Plan v2 se marca como "activa"
       (Aprendizaje para futuros archivos)

5. EXECUTE
   Backend ejecuta plan con Polars
   └─> Guardar en: processed_data/<user_id>/<project_id>/data_v1.parquet

6. STORE
   Guardar metadata en PostgreSQL
   └─> Para análisis y auditoría
```

### Módulos Principales

#### `data_profiler.py`
```python
def profile_data(file_path, sample_size=1000) -> Dict:
    """Analiza archivo y genera perfil JSON"""
```

Características:
- Usa `polars.scan_csv()` para lectura eficiente
- Detecta tipos de datos con heurísticas
- Calcula % de valores faltantes
- Detecta lenguaje con `langdetect`
- Identifica errores comunes (símbolos de moneda, espacios, etc.)

#### `etl_planner.py`
```python
def generate_etl_plan(profile_json) -> Dict:
    """IA genera plan de transformación"""
```

Funciones:
1. **Mapeo Semántico** (`generate_column_mapping`)
   - "identificador" → "customer_id"
   - "Monto" → "total_amount"
   - "Region" → "region"
   - "Fecha Pedido" → "order_date"

2. **Generación de Pasos** (`generate_transformation_steps`)
   - Trim whitespace
   - Convertir a numérico
   - Unificar formatos de fecha
   - Imputar valores faltantes
   - Remover duplicados
   - Renombrar columnas

#### `etl_core.py`
```python
def execute_etl_plan(input_file_path, plan_json, output_dir) -> Dict:
    """Ejecuta plan con Polars"""
```

Acciones:
- `trim_whitespace`: Limpia espacios
- `convert_to_numeric`: Elimina símbolos ($,€) y convierte
- `unify_date_format`: Standardiza fechas a YYYY-MM-DD
- `impute_missing`: Llena valores faltantes (median, forward_fill, etc.)
- `remove_duplicates`: Elimina filas exactas duplicadas
- `rename_columns`: Aplica mapeo de columnas

### Esquema de Base de Datos (Fase 1)

```sql
-- Users (Multi-tenant)
CREATE TABLE users (
    id INT PRIMARY KEY,
    username VARCHAR UNIQUE,
    email VARCHAR UNIQUE,
    hashed_password VARCHAR,
    full_name VARCHAR,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Projects (Scoped to user_id)
CREATE TABLE projects (
    id INT PRIMARY KEY,
    user_id INT REFERENCES users(id),
    project_name VARCHAR,
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    CONSTRAINT unique_project_per_user UNIQUE(user_id, project_name)
);

-- DataFiles (Raw uploads)
CREATE TABLE data_files (
    id INT PRIMARY KEY,
    user_id INT REFERENCES users(id),
    project_id INT REFERENCES projects(id),
    filename VARCHAR,
    original_filename VARCHAR,
    file_path VARCHAR,
    file_type VARCHAR,
    file_size_bytes INT,
    row_count INT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- DataProfiles (Metadata)
CREATE TABLE data_profiles (
    id INT PRIMARY KEY,
    data_file_id INT REFERENCES data_files(id),
    profile_json JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- ETLPlans (RLHF enabled)
CREATE TABLE etl_plans (
    id INT PRIMARY KEY,
    user_id INT REFERENCES users(id),
    project_id INT REFERENCES projects(id),
    data_file_id INT REFERENCES data_files(id),
    plan_name VARCHAR,
    version INT,
    is_active BOOLEAN DEFAULT FALSE,
    plan_json JSONB,
    executed_count INT DEFAULT 0,
    last_executed_at TIMESTAMP,
    output_parquet_path VARCHAR,
    created_at TIMESTAMP DEFAULT NOW()
);
```

## Fase 2: Asistente Interactivo

### Característica A: Prompt-a-Dashboard

**Entrada:**
```
"Muéstrame las ventas por región y un top 5 de productos"
```

**Proceso:**

1. **Análisis de Intención** (`analyze_intent`)
   - Detecta: aggregation, comparison, trending, ranking
   - Identifica métricas y dimensiones

2. **Generación de Queries** (`generate_polars_queries`)
   ```python
   # Query 1: Group by region
   df.group_by('region').agg(
       pl.col('total_amount').sum().alias('Ventas_Totales')
   )
   
   # Query 2: Top 5 productos
   df.group_by('producto').agg(
       pl.col('total_amount').sum()
   ).sort('total_amount', descending=True).head(5)
   ```

3. **Generación de Layout** (`generate_dashboard_layout`)
   ```json
   {
       "type": "streamlit_barchart",
       "data_source": "query_1",
       "title": "Ventas Totales por Región"
   }
   ```

4. **Ejecución en Frontend**
   - Backend ejecuta queries contra Parquet
   - Streamlit renderiza gráficos dinámicamente
   - Dashboard se actualiza en tiempo real

### Característica B: Respuestas Grounded (RAG)

**Entrada:**
```
"¿Por qué bajaron las ventas en el Norte?"
```

**Proceso:**

1. **Análisis de Pregunta** (`analyze_question_intent`)
   - Tipo: why, what, how, when
   - Entidades: region, product, customer
   - Tiempo: comparación temporal

2. **Generación de Queries** (`generate_context_queries`)
   ```
   - Overall metrics
   - By region (si aplica)
   - Region trends (si hay time comparison)
   - By product (si aplica)
   ```

3. **Ejecución de Queries**
   - Polars ejecuta contra Parquet
   - Retorna contexto real

4. **Generación de Respuesta** (`generate_grounded_response`)
   - **REGLA CRÍTICA**: Solo usa datos del contexto
   - Si no hay datos: "No tengo esa información"
   - Respuesta incluye: números, comparaciones, explicaciones

5. **RLHF Feedback**
   - Usuario: 👍 (correcto) o 👎 (incorrecto)
   - Si incorrecto: usuario proporciona respuesta correcta
   - Feedback se guarda en BD

### Módulos Principales (Fase 2)

#### `analysis_planner.py`
```python
def generate_analysis_plan(prompt, available_columns) -> Dict:
    """Convierte prompt natural a plan JSON"""
```

#### `rag_engine.py`
```python
class RAGEngine:
    def answer_question(question) -> Dict:
        """Responde con contexto y datos"""
    
    def find_similar_feedback(question) -> List:
        """Busca preguntas similares corregidas"""
```

## API Endpoints

### Autenticación

```
POST /register
  Body: {username, email, password, full_name}
  Response: {access_token, token_type, user_id}

POST /login
  Body: {username, password}
  Response: {access_token, token_type, user_id}
```

### Proyectos

```
POST /projects
  Header: Authorization: Bearer <token>
  Body: {project_name, description}
  Response: {id, project_name, description}

GET /projects
  Header: Authorization: Bearer <token>
  Response: [{id, project_name, description}]
```

### Datos

```
POST /upload_file?project_id=<id>
  Header: Authorization: Bearer <token>
  Body: multipart/form-data (file)
  Response: {file_id, filename, profile}

GET /profile/{file_id}
  Header: Authorization: Bearer <token>
  Response: {profile_json}
```

### ETL (Fase 1)

```
POST /etl_plan/generate?file_id=<id>
  Header: Authorization: Bearer <token>
  Response: {plan_id, plan, message}

GET /etl_plan/{plan_id}
  Header: Authorization: Bearer <token>
  Response: {plan}

PUT /etl_plan/{plan_id}
  Header: Authorization: Bearer <token>
  Body: {updated_plan_json}
  Response: {success, new_version}

POST /etl_plan/{plan_id}/execute
  Header: Authorization: Bearer <token>
  Response: {success, output_parquet_path, statistics}
```

### Análisis (Fase 2)

```
POST /analysis_plan?project_id=<id>&prompt=<text>
  Header: Authorization: Bearer <token>
  Response: {queries, dashboard_layout}

POST /analysis?project_id=<id>&prompt=<text>
  Header: Authorization: Bearer <token>
  Response: {results, visualizations}

POST /analysis_question?project_id=<id>&question=<text>
  Header: Authorization: Bearer <token>
  Response: {response, confidence, context}

POST /feedback_analysis
  Header: Authorization: Bearer <token>
  Body: {question, ai_response, is_correct, corrected_response}
  Response: {success}
```

## RLHF (Aprendizaje por Refuerzo)

### RLHF de ETL

**Flujo:**
1. Usuario ve plan_v1
2. Usuario modifica → plan_v2
3. Endpoint `PUT /etl_plan/<plan_id>` guarda v2
4. v2 se marca como `is_active = True`
5. Próximos archivos similares usan v2 automáticamente

**Tabla:**
```sql
CREATE TABLE etl_plans_history (
    id INT PRIMARY KEY,
    plan_id INT,
    version INT,
    plan_json JSONB,
    is_active BOOLEAN,
    created_by INT,
    created_at TIMESTAMP
);
```

### RLHF de Análisis

**Flujo:**
1. Usuario pregunta → IA responde
2. Usuario presiona 👍 o 👎
3. Si 👎: usuario proporciona respuesta correcta
4. Feedback se guarda

**Tabla:**
```sql
CREATE TABLE feedback_analysis (
    id INT PRIMARY KEY,
    user_id INT,
    question TEXT,
    ai_response TEXT,
    ai_is_correct BOOLEAN,
    corrected_response TEXT,
    created_at TIMESTAMP
);
```

**Uso:**
- En `find_similar_feedback()`: busca preguntas similares con correcciones
- Se usa como few-shot examples para mejorar responses futuras
- En producción: integrar con vector similarity para búsqueda más sofisticada

## Seguridad

### Multi-Tenancy
- Todos los queries filtran por `user_id`
- JWT tokens contienen `user_id`
- Validación en cada endpoint

### Autenticación
- JWT con signature
- Expiration time configurable
- Refresh tokens (futura mejora)

### Datos
- Password hashing con bcrypt
- HTTPS en producción
- SQL Injection prevented con SQLAlchemy ORM

## Escalabilidad

### Optimizaciones Actuales
- Polars para paralelismo nativo
- Parquet para lectura columnar eficiente
- PostgreSQL indexing en user_id, project_id
- Caching de metadata

### Mejoras Futuras
- Vector embeddings para RAG similarity
- Cache distribuido (Redis)
- Procesamiento asincrónico con Celery
- Sharding por user_id para BD masiva

## Instalación y Desarrollo

Ver `setup.py` y `README.md` para instrucciones completas.

## Testing

Ejecutar test de integración:
```bash
python test_integration.py
```

Esto valida:
- Profiling de datos
- Generación de planes
- Ejecución de ETL
- Generación de análisis
- RAG engine
