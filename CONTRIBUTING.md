# Contribuir

## Entorno

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pytest httpx
python setup.py
pytest -q
```

## Convenciones

- Mantén el alcance real: el proyecto es un asistente ETL determinista. No describas funciones de IA que no estén implementadas y probadas.
- Añade o actualiza tests en `tests/` para cada cambio de comportamiento.
- No incluyas credenciales, rutas personales ni archivos de datos de clientes en el repositorio.
- Respeta el aislamiento por `user_id` en nuevos endpoints.
- Valida y sanea cualquier nombre de archivo recibido.

## Flujo de pull request

1. Crea una rama descriptiva (`fix/...`, `feat/...`, `docs/...`).
2. Ejecuta `pytest -q` y verifica que pase completo.
3. Describe el problema, el cambio y cómo se probó.
4. Si modificas la API, actualiza `DATA_MODELS.md` y `README.md`.

## Reportar problemas

Incluye versión de Python, sistema operativo, pasos para reproducir, salida esperada y salida real. No adjuntes tokens ni datos sensibles.
