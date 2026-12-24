# Módulos archivados

Estos archivos fueron prototipos exploratorios de la fase 2 nunca conectados a
la API ni al frontend:

- `rag_engine.py`: generaba consultas Polars con `eval()` y no usaba ningún
  modelo de lenguaje, embeddings ni recuperación semántica.
- `analysis_planner.py`: heurísticas de palabras clave para proponer consultas,
  sin integración con el flujo principal.

Se conservan solo como referencia histórica. No forman parte del producto, de
los tests ni de los claims del README.
