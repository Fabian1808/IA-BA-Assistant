# Arquitectura

## Vista general

```text
Streamlit (frontend/app.py)
        │ HTTP + JWT
        ▼
FastAPI (backend/main.py)
  ├── auth.py          JWT + bcrypt
  ├── models.py        SQLAlchemy (SQLite/PostgreSQL)
  ├── data_profiler.py perfil con Polars
  ├── etl_planner.py   reglas -> plan JSON
  └── etl_core.py      ejecución -> Parquet
```

El sistema es un asistente ETL determinista: el perfil del archivo se construye con Polars y el plan se deriva de reglas explícitas. No hay llamadas a modelos de lenguaje ni servicios externos.

## Flujo de datos

1. `POST /register` o `/login` devuelve un JWT firmado con `SECRET_KEY`.
2. `POST /projects` crea un proyecto asociado a `user_id`.
3. `POST /upload_file` valida extensión y tamaño, sanea el nombre original, guarda el archivo con nombre UUID bajo `UPLOAD_FOLDER/<user_id>/<project_id>/`, genera `DataProfile` y persiste el perfil.
4. `POST /etl_plan/generate` toma el perfil y produce:
   - `column_mapping`: heurística de nombres de columna a esquema canónico.
   - `steps`: `trim_whitespace`, `convert_to_numeric`, `unify_date_format`, `impute_missing`, `remove_duplicates`, `rename_columns`.
5. `PUT /etl_plan/{id}` valida el JSON y crea una nueva versión (`is_active=True`), desactivando las anteriores.
6. `POST /etl_plan/{id}/execute` ejecuta el plan con Polars, escribe Parquet en `PROCESSED_DATA_FOLDER/<user_id>/<project_id>/` y registra estadísticas.

## Modelo de datos

- `users`: cuenta y hash bcrypt.
- `projects`: proyecto por usuario.
- `data_files`: archivo crudo, nombre original saneado, tipo y tamaño.
- `data_profiles`: perfil JSON por archivo.
- `etl_plans`: plan JSON versionado, estado activo, ejecuciones y ruta de salida.

Todas las consultas de proyectos, archivos y planes se filtran por `user_id`.

## Decisiones de seguridad

- `SECRET_KEY` obligatoria (mínimo 32 caracteres); sin fallback.
- CORS limitado a `CORS_ORIGINS`.
- Contraseñas con bcrypt y tokens con expiración configurable (`ACCESS_TOKEN_EXPIRE_MINUTES`).
- Extensiones permitidas: `.csv` y `.xlsx`; límite de subida configurable.
- Ruta de guardado generada por el servidor con UUID.

## Configuración

Variables en `.env` (ver `.env.example`):

- `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`
- `DATABASE_URL` (`sqlite:///./data/ai_ba.db` por defecto)
- `CORS_ORIGINS`
- `UPLOAD_FOLDER`, `PROCESSED_DATA_FOLDER`, `MAX_UPLOAD_MB`
- `BACKEND_HOST`, `BACKEND_PORT`, `BACKEND_URL`

## Extensión

Los prototipos `legacy/rag_engine.py` y `legacy/analysis_planner.py` no están conectados a la API y se conservan solo como referencia. Cualquier función de análisis o IA futura debería integrarse con endpoints, UI, tests y documentación verificable.
