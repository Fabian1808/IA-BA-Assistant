# Asistente ETL de Datos

Repositorio histórico: `IA-BA-Assistant`.

Aplicación web para **perfilar archivos CSV/XLSX, generar un plan de limpieza con reglas deterministas y ejecutarlo con Polars**. El objetivo es reducir trabajo repetitivo de preparación de datos y dejar trazabilidad del plan aplicado.

> **Alcance real:** este proyecto **no usa un modelo de lenguaje, embeddings, recuperación aumentada ni entrenamiento con feedback**. El plan ETL se construye con heurísticas explícitas sobre el perfil del archivo (`backend/etl_planner.py`) y se ejecuta con Polars (`backend/etl_core.py`). La documentación previa que anunciaba funciones de IA no implementadas fue retirada.

## Qué resuelve

1. **Autenticación y proyectos por usuario** con JWT y contraseñas hasheadas con bcrypt.
2. **Carga y perfilado** de CSV/XLSX (muestra configurable): tipos inferidos, nulos por columna, valores únicos, idioma detectado y posibles problemas (símbolos de moneda, espacios, fechas inconsistentes, tipos mezclados).
3. **Plan ETL legible en JSON** con mapeo semántico de columnas a un esquema canónico (`customer_id`, `total_amount`, `region`, `order_date`, `product_name`, `quantity`, `category`) y pasos de limpieza.
4. **Edición y versionado del plan**: el usuario puede corregir el JSON y guardar una nueva versión en la base de datos.
5. **Ejecución con Polars** y salida en Parquet, con log de pasos y estadísticas de filas/columnas.

## Flujo

```text
Registro/Login -> Proyecto -> Subir CSV/XLSX -> Perfil de calidad
      -> Generar plan ETL -> Revisar/editar JSON -> Ejecutar
      -> Parquet + log de ejecución
```

## Stack

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite (por defecto) o PostgreSQL, Polars, python-jose, bcrypt.
- **Frontend:** Streamlit.
- **Datos:** CSV/XLSX de entrada; Parquet de salida.

## Inicio rápido

Requisitos: Python 3.11+ (probado con 3.14) y `pip`.

```bash
git clone https://github.com/Fabian1808/IA-BA-Assistant.git
cd IA-BA-Assistant

python -m venv .venv
source .venv/bin/activate          # Linux/macOS
# .venv\Scripts\Activate.ps1       # Windows PowerShell

pip install -r requirements.txt
python setup.py                    # crea carpetas y un .env con SECRET_KEY aleatoria
```

Si ya tienes un `.env`, verifica que `SECRET_KEY` tenga al menos 32 caracteres. Puedes generarla con:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Levanta el backend:

```bash
cd backend
python main.py
# API:   http://127.0.0.1:8000
# Docs:  http://127.0.0.1:8000/docs
```

En otra terminal, levanta el frontend:

```bash
streamlit run frontend/app.py
# UI: http://localhost:8501
```

Con la configuración por defecto se usa `data/ai_ba.db` (SQLite), por lo que no necesitas instalar PostgreSQL para probar el proyecto. Para PostgreSQL define `DATABASE_URL` en `.env`, por ejemplo `postgresql://usuario:password@localhost:5432/ai_ba_db`.

### Docker (opcional)

Crea un `.env` con al menos `SECRET_KEY` y `POSTGRES_PASSWORD` y ejecuta:

```bash
docker compose up -d --build
```

El backend queda en `http://localhost:8000` y el frontend en `http://localhost:8501`. El `docker-compose.yml` usa PostgreSQL 16 y exige las variables indicadas para no incluir credenciales por defecto.

## API principal

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/register` | Crea usuario y devuelve JWT |
| `POST` | `/login` | Devuelve JWT |
| `POST` | `/projects` | Crea proyecto del usuario autenticado |
| `GET` | `/projects` | Lista proyectos del usuario |
| `POST` | `/upload_file?project_id=...` | Sube CSV/XLSX, sanitiza el nombre, guarda y perfila |
| `POST` | `/etl_plan/generate?file_id=...` | Genera plan ETL a partir del perfil |
| `GET` | `/etl_plan/{plan_id}` | Consulta un plan propio |
| `PUT` | `/etl_plan/{plan_id}` | Guarda una nueva versión del plan |
| `POST` | `/etl_plan/{plan_id}/execute` | Ejecuta el plan y guarda Parquet |
| `GET` | `/health` | Health check |

Todos los endpoints excepto `/register`, `/login` y `/health` requieren `Authorization: Bearer <token>`. Cada consulta de proyecto, archivo y plan filtra por `user_id`.

Ejemplo con `curl`:

```bash
curl -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"analista","email":"analista@example.com","password":"Password123!"}'
```

## Seguridad

- `SECRET_KEY` es obligatoria; el backend falla al iniciar si falta o tiene menos de 32 caracteres. No hay secreto por defecto.
- Base local SQLite por defecto; sin credenciales de PostgreSQL embebidas.
- CORS restringido mediante `CORS_ORIGINS` (por defecto `http://localhost:8501,http://127.0.0.1:8501`).
- Subida de archivos: solo `.csv` y `.xlsx`, nombre original saneado con `Path(...).name`, nombre en disco generado con UUID y límite de tamaño (`MAX_UPLOAD_MB`, 25 MB por defecto).
- Aislamiento multi-usuario verificado por tests.

## Tests

```bash
pytest -q
```

La suite cubre registro/login, protección de endpoints, CORS, aislamiento entre usuarios, saneamiento de nombres de archivo, perfilado, generación de plan, versionado, ejecución real con Polars y ausencia de claims de IA no implementada. Se ejecuta en GitHub Actions (`.github/workflows/ci.yml`).

## Estructura

```text
IA-BA-Assistant/
├── backend/
│   ├── main.py            # API FastAPI
│   ├── auth.py            # JWT + bcrypt
│   ├── models.py          # SQLAlchemy
│   ├── init_db.py         # Creación de tablas
│   ├── data_profiler.py   # Perfil de calidad con Polars
│   ├── etl_planner.py     # Plan ETL basado en reglas
│   └── etl_core.py        # Ejecución y salida Parquet
├── frontend/app.py        # UI Streamlit
├── tests/                 # pytest
├── legacy/                # prototipos históricos no conectados a la API
├── generate_example_data.py
├── test_integration.py    # prueba manual del flujo ETL
├── setup.py               # carpetas + .env con secreto aleatorio
└── requirements.txt
```

## Limitaciones conocidas

- El perfil analiza una **muestra** (1000 filas por defecto); no es un escaneo completo del archivo.
- El plan ETL es determinista y heurístico: no comprende el dominio ni valida reglas de negocio.
- El versionado guarda planes nuevos y marca el último como activo, pero la generación automática **no reutiliza** versiones previas de otros archivos.
- No hay análisis exploratorio, dashboards, chat ni visualizaciones: esas funciones quedaron fuera del alcance actual.
- Solo se soportan CSV y XLSX (`.xls` no está soportado por la librería de lectura elegida).
- La UI es funcional pero básica; no hay despliegue público incluido.

## Próximos pasos

- Añadir perfiles de validación configurables por proyecto (reglas de negocio).
- Reutilizar planes activos en archivos con el mismo esquema.
- Exportar el log de ejecución y permitir descarga del Parquet desde la UI.
- Evaluar migraciones con Alembic si se usa PostgreSQL en producción.

## Licencia

MIT. Ver [`LICENSE`](LICENSE).
