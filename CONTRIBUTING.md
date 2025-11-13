# 🤝 Guía de Contribución - AI Business Analyst Assistant

¡Gracias por tu interés en contribuir a este proyecto! Esta guía te ayudará a entender cómo colaborar de manera efectiva.

## 📋 Tabla de Contenidos

1. [Código de Conducta](#código-de-conducta)
2. [¿Cómo Comenzar?](#cómo-comenzar)
3. [Proceso de Desarrollo](#proceso-de-desarrollo)
4. [Pautas de Código](#pautas-de-código)
5. [Enviando Pull Requests](#enviando-pull-requests)
6. [Reportando Bugs](#reportando-bugs)
7. [Solicitando Características](#solicitando-características)

---

## 📜 Código de Conducta

Este proyecto se adhiere a un código de conducta que valora:

- **Respeto**: Trata a todos con cortesía y respeto
- **Inclusión**: Bienvenidas todas las perspectivas y experiencias
- **Constructividad**: Críticas constructivas, no destructivas
- **Profesionalismo**: Mantén un tono profesional en todas las interacciones

**Comportamientos inaceptables:**
- Acoso, discriminación, abuso
- Lenguaje ofensivo o discriminatorio
- Ataques personales

---

## 🚀 ¿Cómo Comenzar?

### 1. Fork el Repositorio

```bash
# En GitHub, haz clic en "Fork"
# Luego clona tu fork:
git clone https://github.com/TU_USUARIO/IA-BA-Assistant.git
cd IA-BA-Assistant
```

### 2. Crea una Rama para tu Cambio

```bash
# Usa nombres descriptivos
git checkout -b feature/nueva-funcionalidad
# o
git checkout -b fix/corregir-bug-x
# o
git checkout -b docs/mejorar-readme
```

### 3. Configura el Entorno

```bash
# Instalar dependencias
python install_dependencies.py

# Verificar instalación
python check_dependencies.py

# Ejecutar tests
python -m pytest tests/
```

---

## 💻 Proceso de Desarrollo

### Estructura del Proyecto

```
IA-BA-Assistant/
├── backend/          # Lógica del servidor (FastAPI)
│   ├── main.py       # Endpoints principales
│   ├── models.py     # Modelos de BD
│   ├── auth.py       # Autenticación JWT
│   ├── data_profiler.py
│   ├── etl_planner.py
│   ├── etl_core.py
│   ├── analysis_planner.py
│   └── rag_engine.py
│
├── frontend/         # Interfaz de usuario (Streamlit)
│   └── app.py
│
├── tests/            # Tests unitarios e integración
│   ├── test_auth.py
│   ├── test_etl.py
│   └── test_analysis.py
│
└── docs/             # Documentación
```

### Haciendo Cambios

**Para nuevas características:**

```python
# 1. Crea función/clase con docstring en español
def nueva_funcionalidad():
    """
    Breve descripción de qué hace.
    
    Returns:
        dict: Descripción de lo que retorna
        
    Raises:
        ValueError: Cuándo se lanza esto
        
    Example:
        >>> resultado = nueva_funcionalidad()
        >>> print(resultado)
    """
    pass

# 2. Escribe tests antes o después
def test_nueva_funcionalidad():
    resultado = nueva_funcionalidad()
    assert resultado is not None
    assert resultado['status'] == 'success'

# 3. Actualiza documentación si es necesario
# 4. Haz commit con mensaje claro
```

**Para correcciones de bugs:**

```python
# 1. Crea test que reproduzca el bug
def test_bug_x_reproduction():
    # Este test falla actualmente
    resultado = funcion_con_bug()
    assert resultado == valor_esperado

# 2. Arregla el código
def funcion_con_bug():
    # Código arreglado
    return valor_esperado

# 3. Verifica que el test pase
# 4. Haz commit explicando el fix
```

---

## 📐 Pautas de Código

### Python

**Formato y Estilo:**

```python
# ✅ Bueno
def calcular_total(precios: list[float]) -> float:
    """Calcula el total de precios.
    
    Args:
        precios: Lista de valores numéricos
        
    Returns:
        float: Suma total de precios
    """
    return sum(precios)

# ❌ Malo
def calc_tot(p):
    return sum(p)
```

**Type Hints:**

```python
# ✅ Con type hints
def procesar_datos(
    archivo: str,
    opciones: dict[str, Any]
) -> dict[str, Any]:
    pass

# ❌ Sin type hints
def procesar_datos(archivo, opciones):
    pass
```

**Docstrings:**

```python
def generar_plan_etl(
    profile: dict,
    user_id: str
) -> dict:
    """
    Genera un plan de transformación ETL automáticamente.
    
    Este método utiliza IA para analizar el perfil de datos
    y generar un plan de transformación inteligente.
    
    Args:
        profile (dict): Perfil de datos generado por data_profiler
        user_id (str): ID del usuario propietario del plan
        
    Returns:
        dict: Plan ETL con estructura:
            {
                'plan_id': str,
                'column_mapping': dict,
                'transformation_steps': list[dict],
                'created_at': datetime
            }
            
    Raises:
        ValueError: Si profile está vacío
        AuthenticationError: Si user_id es inválido
        
    Example:
        >>> profile = {'columns': {...}}
        >>> plan = generar_plan_etl(profile, 'user123')
        >>> print(plan['plan_id'])
    """
    pass
```

**Logging:**

```python
import logging

logger = logging.getLogger(__name__)

# ✅ Bueno
logger.info(f"Iniciando ETL para proyecto {project_id}")
logger.error(f"Error al procesar archivo: {str(e)}", exc_info=True)

# ❌ Malo
print("Debug info")
print(str(error))
```

**Constantes:**

```python
# ✅ Bueno
MAX_FILE_SIZE_MB = 500
DEFAULT_BATCH_SIZE = 1000
POLARS_COMPRESSION = "snappy"

# ❌ Malo
MAX_SIZE = 500
BATCH = 1000
```

### SQL

**Nombrado de Tablas y Columnas:**

```sql
-- ✅ Bueno (snake_case, descriptivo)
CREATE TABLE user_projects (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL,
    project_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);

-- ❌ Malo (camelCase, ambiguo)
CREATE TABLE userProjects (
    id UUID PRIMARY KEY,
    uid UUID NOT NULL,
    name VARCHAR(255),
    created TIMESTAMP
);
```

---

## 📤 Enviando Pull Requests

### Pasos para un PR Exitoso

1. **Actualiza tu rama:**

```bash
git fetch origin
git rebase origin/main
```

2. **Haz commits limpios:**

```bash
# ✅ Bueno
git commit -m "feat: agregar detección automática de idioma en data_profiler"
git commit -m "fix: corregir error en unify_date_format"
git commit -m "docs: actualizar ARCHITECTURE.md con nuevo flujo"

# ❌ Malo
git commit -m "fixes stuff"
git commit -m "WIP"
git commit -m "ajustes varios"
```

3. **Push a tu rama:**

```bash
git push origin feature/nueva-funcionalidad
```

4. **Abre un Pull Request en GitHub:**

```
Título: feat: descripción clara y concisa

Descripción:
## Cambios
- Qué específicamente cambió
- Por qué cambió
- Cómo lo probaste

## Tipo de Cambio
- [ ] Corrección de bug
- [x] Nueva funcionalidad
- [ ] Cambio que rompe compatibilidad
- [ ] Actualización de documentación

## Testing
- [ ] Tests unitarios agregados
- [ ] Tests de integración pasando
- [x] Probado manualmente en local

## Checklist
- [x] Mi código sigue las pautas de estilo
- [x] He ejecutado linting/formatter
- [x] He actualizado documentación
- [ ] Mis cambios rompen tests existentes
```

### Criterios de Aceptación

Tu PR será mergeado si:

- ✅ Los tests pasan (GitHub Actions)
- ✅ No hay conflictos con `main`
- ✅ La cobertura de código no disminuye
- ✅ El código sigue las pautas
- ✅ La documentación está actualizada
- ✅ Al menos 1 mantainer lo aprobó

---

## 🐛 Reportando Bugs

### Plantilla de Bug Report

```markdown
## Descripción
[Descripción clara del bug]

## Pasos para Reproducir
1. Haz esto
2. Luego esto
3. Observa el error

## Comportamiento Esperado
[Lo que debería pasar]

## Comportamiento Actual
[Lo que realmente pasa]

## Información del Sistema
- OS: [Windows/macOS/Linux]
- Python: 3.13
- Versión del Proyecto: [commit hash o versión]

## Logs/Errores
[Copiar error stack trace o logs relevantes]

## Archivos Adjuntos
[Si es posible, archivo CSV de prueba o screenshot]
```

### Dónde Reportar

👉 **Issues → New Issue → Bug Report**

---

## 💡 Solicitando Características

### Plantilla de Feature Request

```markdown
## Descripción
[Descripción clara de la característica]

## Justificación
¿Por qué es necesaria? ¿Qué problema resuelve?

## Propuesta de Implementación
[Opcional: cómo podrías implementarla]

## Ejemplos de Uso
[Cómo la usarían los usuarios]

## Alternativas Consideradas
[Otras soluciones exploradas]

## Información Adicional
[Contexto relevante]
```

---

## 🧪 Testing

### Ejecutar Tests

```bash
# Todos los tests
python -m pytest tests/ -v

# Tests específicos
python -m pytest tests/test_auth.py -v

# Con cobertura
python -m pytest tests/ --cov=backend --cov-report=html
```

### Escribir Tests

```python
# tests/test_etl_planner.py
import pytest
from backend.etl_planner import generar_plan_etl

class TestETLPlanner:
    """Suite de tests para ETL Planner."""
    
    @pytest.fixture
    def sample_profile(self):
        """Proporciona un perfil de datos de prueba."""
        return {
            'columns': {
                'fecha': {'type': 'string'},
                'monto': {'type': 'numeric'}
            }
        }
    
    def test_generar_plan_etl_exitoso(self, sample_profile):
        """Verifica que el plan se genera correctamente."""
        plan = generar_plan_etl(sample_profile, 'user123')
        
        assert plan is not None
        assert 'plan_id' in plan
        assert 'transformation_steps' in plan
        assert len(plan['transformation_steps']) > 0
    
    def test_generar_plan_etl_con_perfil_vacio(self):
        """Verifica manejo de perfil vacío."""
        with pytest.raises(ValueError):
            generar_plan_etl({}, 'user123')
    
    @pytest.mark.parametrize("invalid_user", [None, "", "   "])
    def test_generar_plan_etl_user_invalido(self, sample_profile, invalid_user):
        """Verifica validación de user_id."""
        with pytest.raises(ValueError):
            generar_plan_etl(sample_profile, invalid_user)
```

---

## 📚 Mejorando Documentación

Si quieres mejorar la documentación:

1. **README.md** - Overview general
2. **ARCHITECTURE.md** - Diseño técnico detallado
3. **EXPLICACION_PROYECTO.md** - Guía educativa
4. **QUICKSTART.md** - Inicio rápido (5 minutos)
5. **Docstrings** - Documentación en el código

### Formato de Documentación

```markdown
# Título Principal

Párrafo introductorio clara y conciso.

## Subtítulo

### Punto importante

Explicación detallada.

```bash
# Ejemplo de código
python script.py
```

**Puntos clave:**
- Punto 1
- Punto 2
- Punto 3

> **Nota:** Información importante

```

---

## 🔄 Proceso de Review

Todos los cambios pasan por review. Los reviewers buscan:

- ✅ Funcionalidad correcta
- ✅ Tests adecuados
- ✅ Código limpio y legible
- ✅ Documentación completa
- ✅ Sin regresiones

Se respetuoso con el feedback y abierto a mejoras.

---

## 🎯 Areas donde Contribuir

### Backend
- [ ] Mejorar performance de Polars
- [ ] Agregar nuevos tipos de transformaciones ETL
- [ ] Implementar nuevas intenciones de análisis
- [ ] Mejorar prompt engineering para IA

### Frontend
- [ ] UI/UX improvements
- [ ] Nuevas visualizaciones
- [ ] Modo oscuro
- [ ] Soporte multiidioma

### Documentación
- [ ] Traducción a otros idiomas
- [ ] Más ejemplos de uso
- [ ] Tutoriales en video
- [ ] Troubleshooting guide

### Testing
- [ ] Aumentar cobertura de tests
- [ ] Tests de rendimiento
- [ ] Tests de seguridad
- [ ] Tests de carga

### Devops
- [ ] Mejorar Dockerfiles
- [ ] CI/CD pipeline
- [ ] Monitoring y logging
- [ ] Backup/recovery

---

## 📞 Preguntas o Necesitas Ayuda?

- 💬 **Discusiones:** GitHub Discussions
- 🐛 **Bugs:** GitHub Issues
- 💡 **Ideas:** GitHub Issues (Feature Request)
- 📧 **Email:** [Tu email si lo quieres publicar]

---

## 🙏 Gracias

Gracias por considerar contribuir a este proyecto. ¡Tu tiempo y esfuerzo son valiosos!

---

**Happy coding! 🚀**
