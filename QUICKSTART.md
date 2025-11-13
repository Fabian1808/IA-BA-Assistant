# 🚀 Quick Start - AI-BA Assistant

Comienza en **5 minutos** con este asistente de análisis de datos impulsado por IA.

## Requisitos Previos

- Python 3.9+
- PostgreSQL 12+ (o Docker)
- Git

## Instalación Rápida

### 1. Clonar & Preparar

```bash
git clone <your-repo>
cd ai-ba-assistant
python setup.py
```

Esto:
- ✅ Crea directorios
- ✅ Genera archivo `.env`
- ✅ Instala dependencias
- ✅ Crea datos de ejemplo

### 2. Base de Datos

**Opción A: Local PostgreSQL**
```bash
createdb ai_ba_db
cd backend
python init_db.py
```

**Opción B: Docker**
```bash
docker-compose up postgres -d
cd backend
python init_db.py
```

### 3. Iniciar Backend

```bash
cd backend
python main.py
```

Backend corriendo en: **http://localhost:8000**
Docs: **http://localhost:8000/docs** ← Prueba endpoints aquí

### 4. Iniciar Frontend (nueva terminal)

```bash
streamlit run frontend/app.py
```

Frontend disponible en: **http://localhost:8501**

### 5. Probar Sistema

```bash
python test_integration.py
```

Salida esperada:
```
✅ Data profile generated
✅ ETL Plan generated
✅ Plan executed successfully
✅ Analysis plan generated
✅ All tests completed!
```

## Flujo de Usuario

### Fase 1: ETL (Limpieza)

```
1. Registrarse/Login
   ↓
2. Crear Proyecto
   ↓
3. Subir archivo CSV/Excel
   ├─ Sistema analiza datos
   └─ Genera Perfil
   ↓
4. Revisar Plan ETL auto-generado
   ├─ Ver tipos detectados
   ├─ Ver errores
   └─ Editar si es necesario
   ↓
5. Ejecutar Plan
   └─ Datos limpios guardados en Parquet
```

### Fase 2: Análisis (Inteligencia)

```
1. Dashboard Dinámico
   ├─ Prompt: "Ventas por región"
   └─ Sistema genera gráficos automáticamente
   ↓
2. Chat RAG
   ├─ Pregunta: "¿Por qué bajaron ventas en el Norte?"
   └─ Sistema responde con datos reales
   ↓
3. Feedback
   ├─ 👍 Si es correcto
   └─ 👎 Si es incorrecto → proporcionar respuesta correcta
   
   El sistema APRENDE de tu feedback (RLHF)
```

## Ejemplos de Uso

### Ejemplo 1: Análisis de Ventas

**Datos de entrada:** `ejemplo_ventas.csv`

```
identificador,Monto,Region,Fecha Pedido,Producto,Cantidad
CUST00001,$500,Norte,01/01/2023,Laptop,1
CUST00002,750,Sur ,02/01/2023,Mouse,3
CUST00003,$1200,Este,03/01/2023,Teclado,2
```

**Problema:** Columnas con espacios, símbolos de moneda, mayúsculas inconsistentes

**Solución:**
1. Subir archivo
2. Sistema detecta problemas automáticamente
3. Genera plan:
   ```json
   {
     "steps": [
       {"action": "trim_whitespace", "columns": ["region"]},
       {"action": "convert_to_numeric", "columns": ["total_amount"], "params": {"remove_chars": "$"}},
       {"action": "rename_columns", "column_mapping": {"identificador": "customer_id"}}
     ]
   }
   ```
4. Ejecutar → datos limpios en Parquet

**Análisis Fase 2:**
- Dashboard: "Ventas por región" → genera gráfico dinámicamente
- Chat: "¿Cuál región tiene más ventas?" → responde con números reales

### Ejemplo 2: Feedback RLHF

**Caso 1: Corregir Plan ETL**
```
1. Plan v1: "Impute missing with median"
2. Usuario: "No, usar forward_fill para este campo"
3. Guardar como v2 (activo)
4. Próximos archivos similares usan v2 automáticamente ✨
```

**Caso 2: Corregir Análisis**
```
1. Pregunta: "¿Cuál es el producto más vendido?"
2. IA responde: "Mouse (10 unidades)"
3. Usuario: 👎 "Incorrecto, es Laptop (15 unidades)"
4. Sistema aprende para preguntas similares ✨
```

## API Examples

### Registrarse

```bash
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "juan",
    "email": "juan@example.com",
    "password": "secure123",
    "full_name": "Juan Pérez"
  }'
```

Respuesta:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user_id": 1
}
```

### Crear Proyecto

```bash
curl -X POST http://localhost:8000/projects \
  -H "Authorization: Bearer eyJhbGc..." \
  -H "Content-Type: application/json" \
  -d '{
    "project_name": "Análisis Ventas 2024",
    "description": "Análisis mensual de ventas"
  }'
```

### Subir Archivo

```bash
curl -X POST "http://localhost:8000/upload_file?project_id=1" \
  -H "Authorization: Bearer eyJhbGc..." \
  -F "file=@ejemplo_ventas.csv"
```

### Generar Plan ETL

```bash
curl -X POST "http://localhost:8000/etl_plan/generate?file_id=1" \
  -H "Authorization: Bearer eyJhbGc..."
```

### Ejecutar Plan

```bash
curl -X POST "http://localhost:8000/etl_plan/1/execute" \
  -H "Authorization: Bearer eyJhbGc..."
```

## Documentación

- **README.md** - Descripción general
- **ARCHITECTURE.md** - Diseño técnico detallado
- **API docs** - http://localhost:8000/docs (Swagger UI)

## Solución de Problemas

### "Connection refused" en base de datos

```bash
# Verificar PostgreSQL
psql -l

# O iniciar con Docker
docker-compose up postgres -d

# Verificar DATABASE_URL en .env
cat .env | grep DATABASE_URL
```

### "Import polars not found"

```bash
pip install --upgrade polars
```

### Frontend no se conecta con backend

```bash
# Verificar backend en http://localhost:8000/health
curl http://localhost:8000/health

# Verificar BACKEND_URL en frontend
# (Debe ser http://127.0.0.1:8000, no localhost)
```

### Parquet file not found

```bash
# Verificar que executed plan guardó el archivo
ls -la backend/processed_data/
```

## Deployment

### Docker Compose (Recomendado)

```bash
# Crear y iniciar todos los servicios
docker-compose up

# Frontend: http://localhost:8501
# Backend: http://localhost:8000
# Base de datos: localhost:5432
```

### Cloud Deployment

1. **Backend (FastAPI)**
   - Deploy en: Heroku, AWS Lambda, Google Cloud Run, DigitalOcean
   - Variables de entorno: `DATABASE_URL`, `SECRET_KEY`, etc.

2. **Frontend (Streamlit)**
   - Deploy en: Streamlit Cloud, Heroku, AWS, Google Cloud
   - Apuntar `BACKEND_URL` al endpoint en la nube

3. **Base de datos**
   - PostgreSQL administrado: AWS RDS, Google Cloud SQL, Heroku Postgres

## Próximos Pasos

- [ ] Agregar vector embeddings para RAG similarity mejorada
- [ ] Implementar cache distribuido (Redis)
- [ ] Procesamiento async con Celery
- [ ] Multi-idioma en respuestas
- [ ] Exportar reportes (PDF, Excel)
- [ ] Scheduler para ETL automático
- [ ] Integración con data warehouses (BigQuery, Snowflake)

## Contribuciones

Ver CONTRIBUTING.md

## Soporte

- 📚 Documentación: Ver docs/
- 💬 Issues: GitHub Issues
- 📧 Email: support@example.com

---

**¡Listo para comenzar!** 🚀

¿Dudas? Ejecuta `python test_integration.py` para ver todo funcionando.
