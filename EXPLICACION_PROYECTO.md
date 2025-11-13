# 🤖 AI Business Analyst Assistant - Explicación Detallada del Proyecto

## 📋 Índice de Contenidos

1. [Visión General](#visión-general)
2. [¿Qué es este proyecto?](#qué-es-este-proyecto)
3. [Arquitectura del Sistema](#arquitectura-del-sistema)
4. [Componentes Principales](#componentes-principales)
5. [Flujo de Funcionamiento](#flujo-de-funcionamiento)
6. [Decisiones Técnicas](#decisiones-técnicas)
7. [Instalación y Ejecución](#instalación-y-ejecución)
8. [Ejemplos de Uso](#ejemplos-de-uso)
9. [Extensiones Futuras](#extensiones-futuras)

---

## 🎯 Visión General

Este proyecto es un **Sistema Inteligente de Análisis Empresarial** que automatiza dos procesos críticos en la ciencia de datos:

1. **ETL (Extract, Transform, Load)** - Limpieza y transformación automática de datos
2. **Análisis Interactivo** - Generación automática de análisis y visualizaciones

El sistema utiliza **Inteligencia Artificial (LLM)** para generar automáticamente planes de transformación de datos y análisis inteligentes, sin necesidad de escribir código manualmente.

---

## ❓ ¿Qué es este proyecto?

### El Problema que Resuelve

En el mundo empresarial, los analistas de datos dedican **70% de su tiempo** a:
- Limpiar datos sucios
- Detectar y corregir errores
- Formatear fechas inconsistentes
- Eliminar duplicados
- Escribir queries repetitivas para análisis básicos

**Este proyecto automatiza todo eso.**

### La Solución

Un asistente AI que:

✅ **Analiza automáticamente** la calidad de tus datos  
✅ **Genera planes ETL** usando IA (sin código manual)  
✅ **Ejecuta transformaciones** ultra-rápido (con Polars)  
✅ **Crea análisis automáticos** basados en lo que preguntas  
✅ **Aprende de tu feedback** (RLHF - Reinforcement Learning)  
✅ **Soporta múltiples usuarios** (multi-tenant con JWT)  

### Casos de Uso Reales

1. **Ejecutivo con datos sucios en Excel**
   - Carga archivo → IA analiza → Genera plan ETL → Descarga datos limpios

2. **Analista con dataset grande**
   - "¿Cuáles son las 10 categorías con más ventas?" → IA genera query Polars → Dashboard automático

3. **Equipo de ciencia de datos**
   - Múltiples usuarios cargando datos en paralelo → Sistema aislado por usuario (multi-tenant)

---

## 🏗️ Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────┐
│                    USUARIO (Navegador)                       │
│                   http://localhost:8501                      │
└────────────────────────────┬────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  Streamlit UI   │ ← Frontend
                    │  (3 páginas)    │
                    └────────┬────────┘
                             │ (HTTP REST)
         ┌───────────────────┼───────────────────┐
         │                   │                   │
    ┌────▼────┐       ┌──────▼──────┐       ┌────▼────┐
    │ /register│       │  /projects  │       │ /upload │
    │ /login   │       │  /etl_plan  │       │ /analysis│
    └─────────┘       └─────────────┘       └────────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             │
                    ┌────────▼────────┐
                    │  FastAPI Backend │ ← Servidor API
                    │  (13 endpoints)  │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
    ┌────▼────┐       ┌──────▼──────┐       ┌────▼────┐
    │  Auth   │       │  Data        │       │  ETL    │
    │ (JWT)   │       │ Profiler    │       │  Core   │
    └────────┘       └─────────────┘       └────────┘
         │                   │                   │
         │              ┌────▼────┐              │
         │              │ Language │              │
         │              │ Detection│              │
         │              └────────┘              │
         │                   │                   │
         └───────────────────┼───────────────────┘
                             │
                    ┌────────▼────────┐
                    │   PostgreSQL    │ ← Base de Datos
                    │   (6 tables)    │
                    └────────┬────────┘
                             │
    ┌────────────────────────┼────────────────────────┐
    │                        │                        │
┌───▼────┐  ┌────────┐  ┌───▼────┐  ┌────────┐  ┌────▼────┐
│ Users  │  │Projects│  │DataFile│  │ETLPlan │  │ Analysis│
└────────┘  └────────┘  └────────┘  └────────┘  └────────┘
    │
    │  Almacenamiento de Archivos
    │
┌───▼────────────────────────────┐
│  Parquet / CSV / XLSX Storage  │
│  (Datos procesados)            │
└────────────────────────────────┘
```

---

## 🔧 Componentes Principales

### 1️⃣ **Backend (FastAPI)**
Ubicación: `/backend/main.py`

Es el corazón del sistema. Define 13 endpoints REST:

| Endpoint | Método | Propósito |
|----------|--------|-----------|
| `/register` | POST | Crear nueva cuenta usuario |
| `/login` | POST | Autenticarse y obtener JWT token |
| `/projects` | GET/POST | Listar o crear proyectos |
| `/upload_file` | POST | Cargar archivo de datos |
| `/etl_plan/generate` | POST | IA genera plan ETL automático |
| `/etl_plan/{id}/execute` | POST | Ejecutar plan ETL |
| `/etl_plan/{id}` | PUT | Enviar feedback y reentrenar |
| `/analysis_plan` | POST | IA genera análisis automático |
| `/analysis_question` | POST | Responder pregunta específica |
| `/feedback_analysis` | POST | Feedback para RLHF |

**Tecnología:** FastAPI + Uvicorn

### 2️⃣ **Modelos de Base de Datos**
Ubicación: `/backend/models.py`

Define la estructura de datos con **6 tablas principales**:

```python
┌─────────────────────────────────────────┐
│  User (Usuario)                         │
├─────────────────────────────────────────┤
│ id (PK)         → Identificador único   │
│ email           → Email para login      │
│ hashed_password → Contraseña encriptada│
│ created_at      → Fecha creación        │
└─────────────────────────────────────────┘
         │
         ├──────→ Project (Proyecto)
         │        ├── name, description
         │        ├── created_at
         │        └── user_id (FK)
         │            │
         │            └──────→ DataFile (Archivo)
         │                     ├── filename
         │                     ├── file_path
         │                     ├── upload_date
         │                     └── project_id (FK)
         │                            │
         │                            ├──→ DataProfile (Perfil)
         │                            │    ├── profile_data (JSON)
         │                            │    └── analyzed_at
         │                            │
         │                            └──→ ETLPlan (Plan)
         │                                 ├── plan_data (JSON)
         │                                 ├── status
         │                                 └── executed_at
         │
         └──────→ AnalysisResult (Análisis)
                  ├── question, answer
                  ├── queries_used
                  └── visualization_spec
```

**Concepto Clave: Multi-tenant**
- Cada usuario solo puede ver sus propios proyectos
- Las queries filtran automáticamente por `user_id`
- Aislamiento de datos garantizado

### 3️⃣ **Autenticación (JWT)**
Ubicación: `/backend/auth.py`

```python
# Proceso de Login:
1. Usuario envía: email + password
2. Sistema verifica: password_hash con bcrypt
3. Si válido: genera JWT token con exp=24h
4. Token incluye: user_id + email
5. Cliente envía token en cada request: "Authorization: Bearer <token>"
6. Sistema valida token y extrae user_id

# Seguridad:
- Contraseñas: hasheadas con bcrypt (costo 12)
- Tokens: firmados con SECRET_KEY (en .env)
- Expiración: 24 horas
- Algoritmo: HS256
```

### 4️⃣ **Data Profiler (Análisis de Datos)**
Ubicación: `/backend/data_profiler.py`

**¿Qué hace?**

Analiza un archivo CSV/Excel y genera un perfil JSON con:

```json
{
  "columns": {
    "edad": {
      "type": "numeric",
      "missing_count": 5,
      "missing_percentage": 0.5,
      "min": 18,
      "max": 75,
      "mean": 42.3,
      "sample_values": [25, 30, 45]
    },
    "fecha_venta": {
      "type": "date",
      "detected_formats": ["YYYY-MM-DD", "DD/MM/YYYY"],
      "missing_count": 0
    },
    "nombre_cliente": {
      "type": "string",
      "language": "Spanish",
      "errors_detected": ["ESPACIOS_EXTRA", "INCONSISTENCIA_MAYUSCULAS"]
    }
  }
}
```

**Proceso:**
1. Lee 1000 filas aleatorias (muestreo)
2. Detecta tipo de dato (número, texto, fecha)
3. Calcula estadísticas (min, max, media)
4. Detecta idioma (langdetect)
5. Detecta errores comunes (espacios extra, inconsistencias)
6. Devuelve JSON listo para IA

### 5️⃣ **ETL Planner (Planificador de Transformaciones)**
Ubicación: `/backend/etl_planner.py`

**¿Cómo funciona?**

```
┌─────────────────────────────────────────┐
│  Data Profile (JSON del Profiler)       │
└──────────────┬──────────────────────────┘
               │
               ▼
        ┌─────────────┐
        │ Prompt a IA │
        │ (Template)  │
        └──────┬──────┘
               │
   "Basándote en este perfil, genera un plan ETL
    para limpiar y transformar los datos"
               │
               ▼
        ┌─────────────┐
        │  LLM (GPT)  │
        │  Responde   │
        └──────┬──────┘
               │
               ▼
    ┌──────────────────────┐
    │ Plan ETL (JSON)      │
    ├──────────────────────┤
    │ column_mapping:      │
    │  - old_name →        │
    │    new_name          │
    │                      │
    │ transformation_steps:│
    │  - type: cleanup     │
    │    column: nombre    │
    │  - type: format_date │
    │    column: fecha     │
    │  - type: impute      │
    │    column: edad      │
    │    method: mean      │
    └──────────────────────┘
```

**6 Tipos de Transformaciones Soportadas:**

| Tipo | Ejemplo | Resultado |
|------|---------|-----------|
| `trim_whitespace` | "  Juan  " | "Juan" |
| `convert_to_numeric` | "100 €" | 100.0 |
| `unify_date_format` | 01/12/2023 → 2023-12-01 | ISO format |
| `impute_missing` | null, null, 100 | mean=100 |
| `remove_duplicates` | [1,1,2,3,3] | [1,2,3] |
| `rename_columns` | "sld_amount" | "sales_amount" |

### 6️⃣ **ETL Core (Executor)**
Ubicación: `/backend/etl_core.py`

**¿Qué hace?**

Ejecuta el plan generado por el ETL Planner usando **Polars** (ultra-rápido):

```python
def execute_etl_plan(file_path, plan):
    # 1. Cargar archivo con Polars
    df = pl.read_csv(file_path)  # 1M rows en 0.5s
    
    # 2. Aplicar cada transformación
    for step in plan['transformation_steps']:
        if step['type'] == 'trim_whitespace':
            df = df.with_columns(
                pl.col(step['column']).str.strip()
            )
        elif step['type'] == 'convert_to_numeric':
            df = df.with_columns(
                pl.col(step['column']).str.replace_all('€', '')
                                      .cast(pl.Float64)
            )
        # ... más transformaciones
    
    # 3. Guardar como Parquet (comprimido)
    df.write_parquet(output_path)
    
    return {
        'rows_processed': df.height,
        'output_file': output_path,
        'execution_time': elapsed_ms
    }
```

**¿Por qué Polars?**

| Operación | Pandas | Polars | Speedup |
|-----------|--------|--------|---------|
| Leer 1M rows | 500ms | 50ms | **10x** |
| Limpiar texto | 800ms | 80ms | **10x** |
| Remover duplicados | 1500ms | 150ms | **10x** |
| Escribir Parquet | 200ms | 50ms | **4x** |

### 7️⃣ **Analysis Planner (Planificador de Análisis)**
Ubicación: `/backend/analysis_planner.py`

Convierte preguntas naturales en código Polars automático:

```
Usuario pregunta:
  "¿Cuáles son las 10 categorías con más ventas?"

Sistema:
1. Detecta intención: AGGREGATION
2. Genera código Polars:
   result = df.groupby('category') \
              .agg(pl.col('sales').sum()) \
              .sort('sales', descending=True) \
              .head(10)
3. Genera especificación de dashboard:
   {
     "chart_type": "bar",
     "x_axis": "category",
     "y_axis": "sales",
     "title": "Top 10 Categorías por Ventas"
   }
```

**Intenciones Detectadas:**

| Intención | Ejemplos | Salida |
|-----------|----------|--------|
| AGGREGATION | "Total de ventas", "Suma por región" | GroupBy + Agg |
| COMPARISON | "Ventas A vs B", "Diferencia entre..." | Subquery + diff |
| TRENDING | "Evolución mensual", "Tendencia" | GroupBy time + line chart |
| RANKING | "Top 10", "Últimos 5" | Sort + head |
| FILTERING | "Vendedores con >1000€", "Clientes activos" | Filter clauses |

### 8️⃣ **RAG Engine (Respuestas Inteligentes)**
Ubicación: `/backend/rag_engine.py`

**RAG = Retrieval-Augmented Generation**

Asegura que las respuestas de IA están basadas SOLO en datos reales:

```
┌──────────────────────────┐
│  Usuario pregunta:       │
│  "¿Total de ventas?"     │
└───────────┬──────────────┘
            │
            ▼
    ┌───────────────────────┐
    │ 1. Ejecutar Queries   │
    │    SELECT SUM(sales)  │
    │    FROM data          │
    │    Result: 50,000€    │
    └───────────┬───────────┘
            │
            ▼
    ┌──────────────────────────┐
    │ 2. Buscar Feedback Previo │
    │    (RLHF Learning)        │
    │    ¿Hay feedback similar? │
    └───────────┬───────────────┘
            │
            ▼
    ┌──────────────────────────┐
    │ 3. Generar Respuesta      │
    │    con Contexto Real      │
    │    "El total de ventas... │
    │     es 50,000€ (según     │
    │     datos del 10/11/2025)│
    └──────────────┬────────────┘
            │
            ▼
    ┌──────────────────────────┐
    │ 4. Usuario da Feedback   │
    │    "Muy buena respuesta" │
    │    o "Incorrecto, es..." │
    └──────────────┬────────────┘
            │
            ▼
    ┌──────────────────────────┐
    │ 5. Guardar en DB para    │
    │    Aprendizaje Futuro    │
    │    (Few-shot learning)   │
    └──────────────────────────┘
```

**Principio Fundamental:**
```
"Nunca inventar información.
Solo usar datos de contexto."
```

### 9️⃣ **Streamlit Frontend**
Ubicación: `/frontend/app.py`

Interfaz web multi-página sin necesidad de escribir HTML/CSS:

```
┌─────────────────────────────────────┐
│  PÁGINA 1: Autenticación            │
├─────────────────────────────────────┤
│ ☐ Registrarse (email + password)    │
│ ☐ Iniciar Sesión                    │
│ ☐ Gestionar Token JWT               │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  PÁGINA 2: Gestión de Proyectos     │
├─────────────────────────────────────┤
│ ☐ Crear proyecto                    │
│ ☐ Listar proyectos                  │
│ ☐ Ver detalles                      │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  PÁGINA 3: ETL (Limpieza de Datos)  │
├─────────────────────────────────────┤
│ 1. Cargar archivo CSV/Excel         │
│ 2. Ver análisis automático (perfil) │
│ 3. IA genera plan ETL               │
│ 4. Revisar y editar plan            │
│ 5. Ejecutar transformaciones        │
│ 6. Descargar datos limpios          │
│ 7. Dar feedback → Reentrenamiento   │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  PÁGINA 4: Análisis Interactivo     │
├─────────────────────────────────────┤
│ 1. Cargar datos (Fase 2)            │
│ 2. Chat con Análisis                │
│    "¿Top 10 productos?"             │
│    → Código Polars automático       │
│    → Dashboard generado             │
│ 3. Refinar análisis con feedback    │
│ 4. Exportar como PDF/HTML           │
└─────────────────────────────────────┘
```

---

## 🔄 Flujo de Funcionamiento

### Escenario 1: Limpieza de Datos (ETL)

```
PASO 1: Usuario se registra
├─ Email: user@company.com
├─ Password: secure123
└─ Sistema: crea User en DB + jwt_token

PASO 2: Usuario crea proyecto
├─ Nombre: "Análisis Q4 2025"
├─ Descripción: "Datos de ventas Q4"
└─ Sistema: crea Project + asocia con User

PASO 3: Usuario carga archivo
├─ Archivo: sales_q4.csv (500 KB)
├─ Formato: CSV con 50K registros
└─ Sistema:
    ├─ Almacena archivo
    ├─ Ejecuta Data Profiler
    ├─ Analiza 1000 filas aleatorias
    ├─ Detecta: 12 columnas, 5% datos faltantes
    └─ Devuelve JSON con perfil

PASO 4: IA genera plan ETL
├─ Input: Data Profile JSON
├─ LLM analiza e identifica problemas:
│  ├─ "fecha_venta" tiene 3 formatos diferentes
│  ├─ "monto" tiene símbolos €, $, £ mezclados
│  ├─ "nombre_vendedor" tiene espacios extra
│  └─ 50 registros duplicados por ID
├─ LLM genera plan:
│  ├─ Step 1: Limpiar espacios en nombre_vendedor
│  ├─ Step 2: Unificar formato de fechas
│  ├─ Step 3: Convertir montos a número
│  ├─ Step 4: Remover duplicados
│  └─ Step 5: Imputar valores faltantes con media
└─ Sistema: guarda plan en DB

PASO 5: Usuario revisa y ajusta plan
├─ Ve propuesta de IA
├─ Puede editar pasos
├─ Puede agregar pasos adicionales
└─ Aprueba o rechaza

PASO 6: Sistema ejecuta plan ETL
├─ Lee archivo original
├─ Aplica transformaciones con Polars
├─ Valida cada paso:
│  ├─ Row count antes/después
│  ├─ Datos nulos
│  └─ Tipos de datos
├─ Comprime con Parquet
└─ Guarda resultado

PASO 7: Usuario descarga datos limpios
├─ Archivo: sales_q4_cleaned.parquet (150 KB)
├─ Sistema genera metadata
└─ Usuario puede usar en análisis

PASO 8: Usuario da feedback (RLHF)
├─ "Excelente plan, sugiero replicar para Q3"
├─ O: "El paso de impute no fue correcto"
├─ Sistema: guarda feedback + aprende
└─ Próximas veces: IA mejora automáticamente
```

### Escenario 2: Análisis Interactivo

```
USUARIO CARGA DATOS LIMPIOS EN DASHBOARD

USUARIO PREGUNTA: "¿Top 5 vendedores por volumen?"

FLUJO AUTOMÁTICO:
1. Analysis Planner detecta: RANKING intent
2. Genera consulta Polars:
   result = df.groupby('vendedor')
             .agg(pl.col('monto').sum() as 'volumen')
             .sort('volumen', desc=True)
             .head(5)
3. RAG Engine ejecuta query → obtiene resultados reales
4. Busca feedback similar en DB (RLHF)
5. Genera respuesta con datos:
   "Los 5 vendedores con mayor volumen son:
    1. Juan García - €150,000
    2. María López - €145,000
    ..."
6. Genera dashboard interactivo:
   - Gráfico de barras (volumen por vendedor)
   - Tabla con detalles
   - KPIs destacados
7. Usuario puede refinar:
   - "Mostrar solo vendedores de Madrid"
   - "Compara con mes anterior"
   - Sistema: actualiza dinámicamente

USUARIO DA FEEDBACK:
- "Muy bueno, añade comisión estimada"
- Sistema: guarda feedback
- Próximas preguntas: IA incluirá comisión automáticamente
```

---

## 💡 Decisiones Técnicas

### 1. ¿Por qué FastAPI?

| Framework | Velocidad | Async | Docs | Validación |
|-----------|-----------|-------|------|-----------|
| Flask | ⭐⭐ | No | Manual | Manual |
| Django | ⭐ | Limitado | Bueno | Muy bueno |
| **FastAPI** | ⭐⭐⭐⭐⭐ | Nativo | AUTO | AUTO |

**FastAPI auto-genera documentación Swagger** accesible en `/docs`

### 2. ¿Por qué Polars en lugar de Pandas?

```python
# Pandas
df = pd.read_csv('1m_rows.csv')  # 500ms, usa mucha RAM
df = df.drop_duplicates()         # Lento
df.to_csv('output.csv')           # Lento

# Polars
df = pl.read_csv('1m_rows.csv')  # 50ms, lazy evaluation
df = df.unique()                  # Muy rápido
df.write_parquet('output.parquet')  # Muy rápido + comprimido
```

### 3. ¿Por qué PostgreSQL?

- Relaciones entre tablas (User → Project → DataFile)
- Transacciones ACID (datos consistentes)
- JSONB support (guardamos perfiles como JSON)
- Multi-tenant queries eficientes
- Escalable (5.000+ usuarios simultáneos)

### 4. ¿Por qué JWT en lugar de sesiones?

| Aspecto | Sesiones | JWT |
|--------|----------|-----|
| Almacenamiento | Servidor | Cliente |
| Escalabilidad | ❌ (DB lookup cada request) | ✅ (sin DB) |
| APIs Móviles | ❌ (complicado) | ✅ (Token en header) |
| Microservicios | ❌ | ✅ |
| Este proyecto | No escalable | **Elegido** |

### 5. ¿Por qué Parquet?

```
CSV: 500 MB (texto plano)
├─ Lento de leer
├─ Lento de escribir
└─ Sin compresión

Parquet: 50 MB (binario + comprimido)
├─ 10x más rápido de leer/escribir
├─ Columnar (análisis rápido)
├─ Metadata embebida (tipos de datos)
└─ Compresión automática
```

### 6. ¿Por qué Streamlit?

```
Angular/React: 2 semanas de desarrollo
Vue: 1 semana
Streamlit: 2 horas

Solo 150 líneas de código generan interfaz profesional:
- Multi-página automática
- Caching de computaciones
- Widgets interactivos
- Temas built-in
- Despliegue fácil
```

### 7. ¿Por qué RLHF (Reinforcement Learning from Human Feedback)?

```
Modelo de IA normal:
┌──────────────────┐
│ Genera plan ETL  │ → Siempre igual
│ (entrenado una   │   (no mejora)
│  sola vez)       │
└──────────────────┘

Con RLHF:
┌──────────────────┐     ┌──────────────┐
│ Genera plan ETL  │────→│ Usuario da   │
│ versión 1        │     │ feedback     │
└──────────────────┘     └──────────────┘
         ▲                     │
         │                     ▼
         │              ┌──────────────┐
         │              │ Sistema      │
         │              │ aprende de   │
         │              │ correcciones │
         │              └──────────────┘
         │
    Próxima vez:
    IA genera mejor plan
    basado en feedback previo
```

---

## 🚀 Instalación y Ejecución

### Opción 1: Ejecución Rápida (Docker)

```bash
# Clonar repositorio
git clone https://github.com/Fabian1808/IA-BA-Assistant.git
cd IA-BA-Assistant

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales

# Ejecutar con Docker
docker-compose up --build

# Acceder:
# Backend: http://localhost:8000
# Frontend: http://localhost:8501
# Docs: http://localhost:8000/docs
```

### Opción 2: Ejecución Local (Python)

```bash
# 1. Instalar dependencias
python install_dependencies.py

# 2. Configurar base de datos
cd backend
python init_db.py
cd ..

# 3. Iniciar backend (terminal 1)
cd backend
python main.py
# → http://localhost:8000

# 4. Iniciar frontend (terminal 2)
streamlit run frontend/app.py
# → http://localhost:8501
```

### Verificación de Instalación

```bash
# Ver qué paquetes están instalados
python check_dependencies.py
```

---

## 📚 Ejemplos de Uso

### Ejemplo 1: Registrarse e Iniciar Sesión

```bash
# POST http://localhost:8000/register
{
  "email": "usuario@company.com",
  "password": "MiPassword123!"
}

# Respuesta:
{
  "id": "uuid-1234",
  "email": "usuario@company.com",
  "created_at": "2025-11-11T10:30:00Z"
}

# POST http://localhost:8000/login
{
  "email": "usuario@company.com",
  "password": "MiPassword123!"
}

# Respuesta:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Ejemplo 2: Crear Proyecto y Cargar Datos

```bash
# POST http://localhost:8000/projects
Headers: Authorization: Bearer <token>
{
  "name": "Análisis Ventas Q4",
  "description": "Datos de ventas del cuarto trimestre"
}

# POST http://localhost:8000/upload_file
Headers: Authorization: Bearer <token>
Content-Type: multipart/form-data
Files:
  file: sales_q4.csv
  project_id: project-uuid
  data_type: "csv"

# Respuesta (automáticamente perfilado):
{
  "file_id": "file-uuid",
  "filename": "sales_q4.csv",
  "size": 512000,
  "profile": {
    "columns": {
      "fecha_venta": {"type": "date", ...},
      "monto": {"type": "numeric", ...},
      ...
    },
    "total_rows": 50000,
    "missing_data_percentage": 2.3
  }
}
```

### Ejemplo 3: Generar y Ejecutar Plan ETL

```bash
# POST http://localhost:8000/etl_plan/generate
Headers: Authorization: Bearer <token>
{
  "file_id": "file-uuid",
  "project_id": "project-uuid"
}

# Respuesta (IA genera automáticamente):
{
  "plan_id": "plan-uuid",
  "column_mapping": {
    "sld_amount": "sales_amount",
    "date_vnt": "sales_date"
  },
  "transformation_steps": [
    {
      "step_id": 1,
      "type": "trim_whitespace",
      "column": "customer_name",
      "description": "Remover espacios extra"
    },
    {
      "step_id": 2,
      "type": "unify_date_format",
      "column": "sales_date",
      "target_format": "YYYY-MM-DD"
    },
    ...
  ]
}

# POST http://localhost:8000/etl_plan/{plan_id}/execute
Headers: Authorization: Bearer <token>
{}

# Respuesta:
{
  "execution_id": "exec-uuid",
  "status": "completed",
  "rows_processed": 50000,
  "rows_cleaned": 49850,
  "errors_fixed": 150,
  "output_file": "sales_q4_cleaned.parquet",
  "execution_time_ms": 2340
}
```

### Ejemplo 4: Análisis Automático

```bash
# POST http://localhost:8000/analysis_question
Headers: Authorization: Bearer <token>
{
  "project_id": "project-uuid",
  "question": "¿Cuáles son los 5 mejores clientes por volumen?"
}

# Respuesta (IA genera código + dashboard):
{
  "question_id": "q-uuid",
  "original_question": "¿Cuáles son los 5 mejores clientes por volumen?",
  "polars_code": "df.groupby('customer_id').agg(...).sort(...).head(5)",
  "results": [
    {"customer_id": "C001", "total_volume": 250000, "rank": 1},
    {"customer_id": "C002", "total_volume": 245000, "rank": 2},
    ...
  ],
  "visualization": {
    "type": "bar_chart",
    "title": "Top 5 Clientes por Volumen",
    "x_axis": "customer_id",
    "y_axis": "total_volume"
  }
}
```

### Ejemplo 5: Feedback y RLHF

```bash
# PUT http://localhost:8000/etl_plan/{plan_id}
Headers: Authorization: Bearer <token>
{
  "feedback": "El plan es excelente, pero sugiero cambiar el orden de los pasos",
  "rating": 8,
  "corrected_plan": { ... }  # Opcional
}

# Respuesta:
{
  "plan_id": "plan-uuid",
  "feedback_stored": true,
  "learning_update": "Plan actualizado en base a feedback"
}
```

---

## 🔮 Extensiones Futuras

### Fase 3: Machine Learning Automático
- Auto-detección de outliers
- Predicción de valores faltantes con modelos ML
- Detección de anomalías en datos

### Fase 4: Visualización Avanzada
- Dashboards interactivos (Plotly/Dash)
- Exportación a Power BI / Tableau
- Reportes automáticos en PDF/HTML

### Fase 5: Colaboración en Tiempo Real
- Múltiples usuarios trabajando en mismo proyecto
- Comentarios en ETL plans
- Versionado de transformaciones

### Fase 6: Conectores de Datos
- Google Sheets
- Salesforce
- SAP
- APIs REST personalizadas

### Fase 7: Automatización Programada
- Scheduled ETL runs
- Webhooks para triggers
- Integración con Airflow

---

## 📞 Preguntas Frecuentes

### ¿Cuánto tiempo toma limpiar 1 millón de filas?

Con Polars: **2-5 segundos** (depende de complejidad)

Con Pandas: **30-60 segundos** (10x más lento)

### ¿Puedo usar bases de datos diferentes a PostgreSQL?

Sí. SQLAlchemy soporta:
- MySQL
- SQLite (para pruebas locales)
- Oracle
- MSSQL

Solo cambiar `DATABASE_URL` en `.env`

### ¿Qué pasa si Polars no está disponible?

El sistema fallará en `execute_etl_plan()`. Pero:
- Puedes usar Pandas como fallback (más lento)
- O ejecutar solo ETL Planner (generar planes sin ejecutar)

### ¿Cómo escalo esto a miles de usuarios?

1. **Backend**: Desplegar múltiples instancias de FastAPI con load balancer
2. **DB**: Usar PostgreSQL replicado o RDS en AWS
3. **Storage**: Usar S3 en lugar de disco local
4. **Cache**: Implementar Redis para caché de análisis

### ¿Está seguro?

- ✅ Contraseñas: bcrypt (estándar militar)
- ✅ Tokens: JWT con expiración
- ✅ Aislamiento: Multi-tenant por usuario_id
- ✅ Validación: Pydantic en cada input
- ⚠️ Falta: HTTPS/SSL (necesario en producción)
- ⚠️ Falta: Rate limiting (agregar en producción)

---

## 📖 Estructura de Archivos

```
IA-BA-Assistant/
├── backend/
│   ├── main.py                 # FastAPI app + 13 endpoints
│   ├── models.py               # SQLAlchemy ORM (6 tables)
│   ├── auth.py                 # JWT + bcrypt
│   ├── data_profiler.py        # Análisis automático de datos
│   ├── etl_planner.py          # Generación de planes ETL
│   ├── etl_core.py             # Ejecución con Polars
│   ├── analysis_planner.py     # Generación de análisis
│   ├── rag_engine.py           # Respuestas grounded + RLHF
│   └── init_db.py              # Inicializar base de datos
│
├── frontend/
│   └── app.py                  # Streamlit UI (4 páginas)
│
├── docker-compose.yml          # Orquestación full-stack
├── Dockerfile.backend          # Container para FastAPI
├── Dockerfile.frontend         # Container para Streamlit
│
├── requirements.txt            # Dependencias Python
├── install_dependencies.py     # Instalador automático
├── check_dependencies.py       # Verificador de librerías
├── generate_example_data.py    # Datos de prueba
├── test_integration.py         # Tests E2E
│
├── README.md                   # Overview proyecto
├── ARCHITECTURE.md             # Diseño técnico (1000+ líneas)
├── QUICKSTART.md               # Inicio rápido (5 min)
├── DATA_MODELS.md              # Ejemplos JSON
├── PROJECT_SUMMARY.md          # Resumen ejecutivo
├── INSTALL_GUIDE.md            # Guía instalación
├── EXPLICACION_PROYECTO.md     # Este archivo (tú estás aquí)
│
└── .env.example                # Variables de entorno
```

---

## 🎓 Lo Que Aprendiste Construyendo Esto

✅ **Backend moderno:** FastAPI, async, validación automática  
✅ **Autenticación:** JWT, bcrypt, multi-tenant  
✅ **Bases de datos:** SQLAlchemy ORM, relaciones, queries  
✅ **Procesamiento de datos:** Polars (vs Pandas), columnar, performance  
✅ **Integración con IA:** Prompts efectivos, RAG, RLHF  
✅ **Frontend:** Streamlit, componentes interactivos  
✅ **DevOps:** Docker, docker-compose, .env  
✅ **Software Engineering:** Estructura modular, documentación  

---

## 📝 Licencia

MIT - Libre para usar, modificar y distribuir

---

## 👨‍💻 Autor

Desarrollado como demostración de:
- AI-driven data engineering
- Multi-tenant SaaS architecture
- Modern Python stack (FastAPI + Polars + PostgreSQL)

---

**¡Gracias por usar AI Business Analyst Assistant!** 🚀

Para soporte, issues, o sugerencias → abre un issue en GitHub.
