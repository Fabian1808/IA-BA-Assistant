# Guía de inicio rápido

## 1. Instalar

```bash
python -m venv .venv
source .venv/bin/activate          # Linux/macOS
# .venv\Scripts\Activate.ps1       # Windows PowerShell
pip install -r requirements.txt
python setup.py
```

`setup.py` crea las carpetas necesarias y un `.env` con un `SECRET_KEY` aleatorio. Si ya existe `.env`, no lo sobrescribe.

## 2. Backend

```bash
cd backend
python main.py
```

- API: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`

Usa SQLite en `data/ai_ba.db`. Para PostgreSQL edita `DATABASE_URL` en `.env`.

## 3. Frontend

En otra terminal, desde la raíz del repositorio:

```bash
streamlit run frontend/app.py
```

Abre `http://localhost:8501`, crea una cuenta, crea un proyecto y sube un CSV o XLSX.

## 4. Probar con datos de ejemplo

```bash
python test_integration.py
```

Genera `backend/uploads/example/ejemplo_ventas.csv`, lo perfila, crea un plan y ejecuta la limpieza en `backend/processed_data/demo/`.

## 5. Tests

```bash
pytest -q
```

## Solución de problemas

- **`SECRET_KEY no está definida...`**: copia `.env.example` a `.env` y coloca un valor aleatorio de 32+ caracteres, o ejecuta `python setup.py`.
- **El frontend no conecta**: confirma que el backend esté en `http://127.0.0.1:8000` y que `BACKEND_URL` coincida.
- **Error de CORS**: agrega el origen del frontend a `CORS_ORIGINS` separado por comas.
- **Archivo rechazado**: solo se aceptan `.csv` y `.xlsx` hasta `MAX_UPLOAD_MB`.
