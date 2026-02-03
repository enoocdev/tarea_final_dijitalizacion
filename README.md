# 🎵 API REST de Discos Musicales

[![CI Pipeline](https://github.com/TU_USUARIO/TU_REPO/actions/workflows/ci.yml/badge.svg)](https://github.com/TU_USUARIO/TU_REPO/actions/workflows/ci.yml)

API REST desarrollada con **FastAPI** para gestionar una colección de discos musicales. Este proyecto incluye tests unitarios, tests end-to-end y un pipeline de integración continua con GitHub Actions.

## 📋 Descripción del Servicio

Esta API permite gestionar una colección de discos musicales con las siguientes funcionalidades:

- **Crear discos**: Añadir nuevos discos con título, artista, año de publicación y género.
- **Listar discos**: Obtener todos los discos de la colección.
- **Buscar por ID**: Obtener un disco específico por su identificador.
- **Filtrar por año**: Recuperar discos publicados antes de un año determinado (lógica de negocio principal).

### Recurso Principal: `/albums`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/albums` | Crear un nuevo disco |
| `GET` | `/albums` | Obtener todos los discos |
| `GET` | `/albums/{id}` | Obtener un disco por ID |
| `GET` | `/albums/before/{year}` | Obtener discos publicados antes de un año |
| `DELETE` | `/albums` | Eliminar todos los discos |

### Modelo de Datos

```json
{
  "id": 1,
  "titulo": "Thriller",
  "artista": "Michael Jackson",
  "año_publicacion": 1982,
  "genero": "Pop"
}
```

## 📁 Estructura del Proyecto

```
.
├── .github/
│   └── workflows/
│       └── ci.yml              # Pipeline de GitHub Actions
├── app/
│   ├── __init__.py
│   ├── main.py                 # Aplicación FastAPI y endpoints
│   ├── models.py               # Modelos Pydantic (validación)
│   └── services.py             # Lógica de negocio (AlbumService)
├── tests/
│   ├── __init__.py
│   ├── test_unit.py            # Tests unitarios
│   └── test_e2e.py             # Tests end-to-end
├── requirements.txt            # Dependencias del proyecto
├── pyproject.toml              # Configuración de herramientas
└── README.md                   # Este archivo
```

### Descripción de los Módulos

| Archivo | Descripción |
|---------|-------------|
| `app/main.py` | Define la aplicación FastAPI y todos los endpoints de la API |
| `app/models.py` | Contiene los modelos Pydantic para validación de entrada/salida |
| `app/services.py` | Implementa `AlbumService` con la lógica de negocio |
| `tests/test_unit.py` | Tests unitarios que no requieren la API arrancada |
| `tests/test_e2e.py` | Tests end-to-end que realizan peticiones HTTP reales |

## 🔄 Pipeline de GitHub Actions

El pipeline de CI se ejecuta automáticamente en cada `push` y `pull request` a las ramas `main`, `master` y `develop`.

### Diagrama del Pipeline

```
┌─────────────────┐
│   🔍 Lint       │
│   (Ruff)        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 🧪 Tests        │
│   Unitarios     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 🌐 Tests E2E    │
│ (API arrancada) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ ✅ Pipeline     │
│   Completado    │
└─────────────────┘
```

### Jobs del Pipeline

#### 1. 🔍 Lint (Análisis Estático)
- Instala `ruff` como linter
- Verifica errores de código y estilo
- Verifica el formato del código

#### 2. 🧪 Tests Unitarios
- Instala todas las dependencias
- Ejecuta `pytest tests/test_unit.py`
- **No requiere** que la API esté arrancada

#### 3. 🌐 Tests End-to-End
- Instala todas las dependencias
- **Arranca la API** en segundo plano
- Espera a que la API esté lista
- Ejecuta `pytest tests/test_e2e.py`
- Detiene la API al finalizar

## 🚀 Cómo se Arranca la API en el Pipeline

En el job de tests E2E, la API se arranca de la siguiente manera:

```yaml
- name: 🚀 Arrancar la API en segundo plano
  run: |
    uvicorn app.main:app --host 0.0.0.0 --port 8000 &
    echo "Esperando a que la API esté lista..."
    sleep 5

- name: ❤️ Verificar que la API está funcionando
  run: |
    curl --retry 5 --retry-delay 2 --retry-connrefused http://localhost:8000/health
```

**Explicación:**
1. **`uvicorn ... &`**: El `&` al final ejecuta el comando en segundo plano, permitiendo que el pipeline continúe.
2. **`sleep 5`**: Pausa de 5 segundos para dar tiempo a que la API arranque.
3. **`curl --retry`**: Verifica que la API responde correctamente antes de ejecutar los tests.

## 🧪 Ejecución de Tests End-to-End

Los tests E2E se ejecutan con la variable de entorno `API_BASE_URL`:

```yaml
- name: 🌐 Ejecutar tests end-to-end
  env:
    API_BASE_URL: http://localhost:8000
  run: pytest tests/test_e2e.py -v --tb=short
```

Los tests utilizan la librería `requests` para realizar peticiones HTTP reales contra la API en funcionamiento, verificando:
- Códigos de estado HTTP (200, 201, 404, 422)
- Contenido de las respuestas JSON
- Comportamiento correcto de la lógica de negocio

## 🛠️ Ejecución Local

### Requisitos
- Python 3.10 o superior
- pip

### Instalación

```bash
# Clonar el repositorio
git clone https://github.com/TU_USUARIO/TU_REPO.git
cd TU_REPO

# Crear entorno virtual (opcional pero recomendado)
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows

# Instalar dependencias
pip install -r requirements.txt
```

### Arrancar la API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

La API estará disponible en:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Ejecutar Tests

```bash
# Tests unitarios (no requieren API arrancada)
pytest tests/test_unit.py -v

# Tests end-to-end (requieren API arrancada)
# Terminal 1: arrancar API
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Terminal 2: ejecutar tests
pytest tests/test_e2e.py -v

# Ejecutar todos los tests
pytest -v
```

### Ejecutar Linter

```bash
# Verificar errores
ruff check .

# Verificar formato
ruff format --check .

# Corregir automáticamente
ruff check --fix .
ruff format .
```

## 🐛 Problemas Encontrados y Soluciones

### 1. Sincronización entre arranque de API y tests E2E

**Problema**: Los tests E2E fallaban porque intentaban conectarse a la API antes de que estuviera completamente arrancada.

**Solución**: 
- Añadir un `sleep 5` después de arrancar la API
- Usar `curl --retry` para verificar que la API responde antes de ejecutar los tests
- Configurar un endpoint `/health` específico para health checks

### 2. Almacenamiento de datos entre tests

**Problema**: Los tests E2E interferían entre sí porque los datos persistían entre ejecuciones.

**Solución**: 
- Implementar un endpoint `DELETE /albums` para limpiar los datos
- Usar un fixture `autouse=True` en pytest que limpia los datos antes y después de cada test

### 3. Validación de años en el endpoint especial

**Problema**: El endpoint `GET /albums/before/{year}` necesitaba validar el rango de años tanto en el modelo como en la lógica de negocio.

**Solución**:
- Validación en Pydantic con `Field(ge=1900, le=2100)` para la creación
- Validación adicional en `AlbumService.published_before()` con excepción personalizada
- Query parameter con validación en el endpoint

### 4. Diferenciación entre tests unitarios y E2E

**Problema**: Había confusión sobre qué tests necesitaban la API arrancada.

**Solución**:
- Separar claramente en archivos distintos: `test_unit.py` y `test_e2e.py`
- Los tests unitarios prueban directamente `AlbumService` sin HTTP
- Los tests E2E usan `httpx` para peticiones HTTP reales

## 🚀 Posibles Mejoras

### Corto Plazo
- [ ] Añadir endpoint `DELETE /albums/{id}` para eliminar un disco específico
- [ ] Añadir endpoint `PUT /albums/{id}` para actualizar un disco
- [ ] Implementar paginación en `GET /albums`
- [ ] Añadir más filtros (por género, por artista)

### Medio Plazo
- [ ] Persistencia con base de datos (SQLite, PostgreSQL)
- [ ] Autenticación con JWT
- [ ] Rate limiting
- [ ] Cache con Redis

### Pipeline CI/CD
- [ ] Añadir coverage de tests con `pytest-cov`
- [ ] Publicar reporte de coverage en el PR
- [ ] Despliegue automático a un servicio cloud (Railway, Render, etc.)
- [ ] Tests de carga con Locust

### Documentación
- [ ] Añadir ejemplos de uso con `curl`
- [ ] Generar documentación con MkDocs
- [ ] Añadir diagrama de arquitectura

## 📚 Tecnologías Utilizadas

| Tecnología | Versión | Uso |
|------------|---------|-----|
| Python | 3.11+ | Lenguaje de programación |
| FastAPI | 0.109+ | Framework web |
| Pydantic | 2.5+ | Validación de datos |
| Uvicorn | 0.27+ | Servidor ASGI |
| pytest | 8.0+ | Framework de testing |
| requests | 2.31+ | Cliente HTTP para tests E2E |
| Ruff | 0.2+ | Linter y formatter |

## 📄 Licencia

Este proyecto es de uso educativo.

---

Desarrollado como parte de la asignatura PSP - Digitalización 📚
