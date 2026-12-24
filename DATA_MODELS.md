# Modelos y ejemplos de API

## Autenticación

```json
POST /register
{
  "username": "analista",
  "email": "analista@example.com",
  "password": "Password123!",
  "full_name": "Nombre Apellido"
}
```

Respuesta:

```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user_id": 1
}
```

`POST /login` recibe `username` y `password` y devuelve la misma estructura.

## Proyectos

```json
POST /projects
{"project_name": "Ventas 2026", "description": "Limpieza mensual"}
```

`GET /projects` devuelve la lista de proyectos del usuario autenticado.

## Subida y perfil

```http
POST /upload_file?project_id=1
Authorization: Bearer <token>
Content-Type: multipart/form-data

file=<archivo.csv>
```

Respuesta (resumida):

```json
{
  "file_id": 1,
  "filename": "ventas.csv",
  "upload_status": "success",
  "profile": {
    "sampled_rows": 1000,
    "column_count": 6,
    "column_names_original": ["identificador", "Monto", "Region", "Fecha Pedido", "Producto", "Cantidad"],
    "column_types_inferred": {"identificador": "String", "Cantidad": "Int64"},
    "missing_values_pct": {"Monto": 2.5},
    "language_detected": {"Region": {"es": 100.0}},
    "potential_errors_detected": [
      "Columna 'Monto' contiene símbolos de moneda ($, €, £). Posible campo numérico con formato incorrecto."
    ]
  }
}
```

## Plan ETL

```http
POST /etl_plan/generate?file_id=1&plan_name=Limpieza
Authorization: Bearer <token>
```

Respuesta (resumida):

```json
{
  "plan_id": 1,
  "plan": {
    "pipeline_name": "Limpieza",
    "version": 1,
    "column_mapping": {
      "identificador": "customer_id",
      "Monto": "total_amount",
      "Region": "region",
      "Fecha Pedido": "order_date",
      "Producto": "product_name",
      "Cantidad": "quantity"
    },
    "steps": [
      {
        "action": "trim_whitespace",
        "columns": ["customer_id", "region", "product_name"],
        "description": "Remove leading/trailing whitespace from all text columns"
      },
      {
        "action": "convert_to_numeric",
        "columns": ["total_amount"],
        "params": {"remove_chars": "$€£,", "errors": "null"},
        "description": "Remove currency symbols and convert to numeric"
      }
    ]
  }
}
```

`PUT /etl_plan/{plan_id}` recibe el plan JSON editado y crea una nueva versión:

```json
{
  "success": true,
  "plan_id": 2,
  "new_version": 2,
  "message": "Plan guardado como v2.",
  "plan": {"...": "..."}
}
```

## Ejecución

```http
POST /etl_plan/2/execute
Authorization: Bearer <token>
```

Respuesta (resumida):

```json
{
  "success": true,
  "plan_id": 2,
  "output_parquet_path": "backend/processed_data/1/1/data_v1_20260101_120000.parquet",
  "execution_log": [
    {"action": "trim_whitespace", "status": "success", "rows_after": 1000}
  ],
  "statistics": {
    "original_rows": 1000,
    "final_rows": 985,
    "rows_removed": 15,
    "original_columns": 6,
    "final_columns": 6
  }
}
```

## Errores comunes

| Código | Motivo |
|---|---|
| `400` | Extensión no soportada, plan inválido o falta de perfil |
| `401` | Token ausente, inválido o expirado; credenciales incorrectas |
| `404` | Proyecto, archivo o plan inexistente o de otro usuario |
| `413` | Archivo mayor a `MAX_UPLOAD_MB` |
| `422` | Error de validación del cuerpo (por ejemplo, contraseña corta) |
