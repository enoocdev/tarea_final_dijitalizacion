"""
Tests End-to-End para la API de Discos Musicales.

Estos tests realizan peticiones HTTP reales contra la API en funcionamiento.
Requieren que la API esté arrancada antes de ejecutarlos.

Para ejecutar localmente:
1. Arrancar la API: uvicorn app.main:app --host 0.0.0.0 --port 8000
2. Ejecutar tests: pytest tests/test_e2e.py -v

En el pipeline de GitHub Actions, la API se arranca automáticamente antes de estos tests.
"""

import os

import pytest
import requests

# URL base de la API - configurable mediante variable de entorno
BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


@pytest.fixture(autouse=True)
def clean_albums():
    """Fixture que limpia los discos antes y después de cada test."""
    # Limpiar antes del test
    requests.delete(f"{BASE_URL}/albums")
    yield
    # Limpiar después del test
    requests.delete(f"{BASE_URL}/albums")


class TestHealthEndpoints:
    """Tests E2E para los endpoints de salud."""

    def test_root_endpoint(self):
        """Test E2E: el endpoint raíz devuelve información de la API."""
        response = requests.get(f"{BASE_URL}/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert data["version"] == "1.0.0"

    def test_health_check(self):
        """Test E2E: el endpoint de health check indica que la API está sana."""
        response = requests.get(f"{BASE_URL}/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestCreateAlbum:
    """Tests E2E para la creación de discos (POST /albums)."""

    def test_create_album_success(self):
        """Test E2E: crear un disco con datos válidos devuelve 201."""
        album_data = {
            "titulo": "Thriller",
            "artista": "Michael Jackson",
            "año_publicacion": 1982,
            "genero": "Pop",
        }

        response = requests.post(f"{BASE_URL}/albums", json=album_data)

        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "Disco creado exitosamente"
        assert data["album"]["titulo"] == "Thriller"
        assert data["album"]["artista"] == "Michael Jackson"
        assert data["album"]["año_publicacion"] == 1982
        assert data["album"]["genero"] == "Pop"
        assert "id" in data["album"]

    def test_create_album_returns_id(self):
        """Test E2E: el disco creado tiene un ID asignado."""
        album_data = {
            "titulo": "Abbey Road",
            "artista": "The Beatles",
            "año_publicacion": 1969,
            "genero": "Rock",
        }

        response = requests.post(f"{BASE_URL}/albums", json=album_data)

        assert response.status_code == 201
        data = response.json()
        assert isinstance(data["album"]["id"], int)
        assert data["album"]["id"] > 0

    def test_create_album_invalid_year_too_low(self):
        """Test E2E: crear disco con año inválido (muy bajo) devuelve 422."""
        album_data = {
            "titulo": "Test",
            "artista": "Test",
            "año_publicacion": 1800,
            "genero": "Rock",
        }

        response = requests.post(f"{BASE_URL}/albums", json=album_data)

        assert response.status_code == 422

    def test_create_album_invalid_year_too_high(self):
        """Test E2E: crear disco con año inválido (muy alto) devuelve 422."""
        album_data = {
            "titulo": "Test",
            "artista": "Test",
            "año_publicacion": 2200,
            "genero": "Rock",
        }

        response = requests.post(f"{BASE_URL}/albums", json=album_data)

        assert response.status_code == 422

    def test_create_album_missing_required_field(self):
        """Test E2E: crear disco sin campo obligatorio devuelve 422."""
        album_data = {
            "titulo": "Test",
            # Falta 'artista'
            "año_publicacion": 2000,
            "genero": "Rock",
        }

        response = requests.post(f"{BASE_URL}/albums", json=album_data)

        assert response.status_code == 422

    def test_create_album_empty_title(self):
        """Test E2E: crear disco con título vacío devuelve 422."""
        album_data = {"titulo": "", "artista": "Test", "año_publicacion": 2000, "genero": "Rock"}

        response = requests.post(f"{BASE_URL}/albums", json=album_data)

        assert response.status_code == 422


class TestGetAlbums:
    """Tests E2E para obtener discos (GET /albums)."""

    def test_get_albums_empty(self):
        """Test E2E: obtener discos cuando no hay ninguno devuelve lista vacía."""
        response = requests.get(f"{BASE_URL}/albums")

        assert response.status_code == 200
        assert response.json() == []

    def test_get_albums_with_data(self):
        """Test E2E: obtener discos después de crear algunos."""
        # Crear discos
        albums_to_create = [
            {
                "titulo": "Thriller",
                "artista": "Michael Jackson",
                "año_publicacion": 1982,
                "genero": "Pop",
            },
            {
                "titulo": "Abbey Road",
                "artista": "The Beatles",
                "año_publicacion": 1969,
                "genero": "Rock",
            },
        ]

        for album in albums_to_create:
            requests.post(f"{BASE_URL}/albums", json=album)

        response = requests.get(f"{BASE_URL}/albums")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_album_by_id(self):
        """Test E2E: obtener un disco específico por ID."""
        # Crear disco
        album_data = {
            "titulo": "Nevermind",
            "artista": "Nirvana",
            "año_publicacion": 1991,
            "genero": "Grunge",
        }
        create_response = requests.post(f"{BASE_URL}/albums", json=album_data)
        album_id = create_response.json()["album"]["id"]

        # Obtener por ID
        response = requests.get(f"{BASE_URL}/albums/{album_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["titulo"] == "Nevermind"
        assert data["id"] == album_id

    def test_get_album_not_found(self):
        """Test E2E: obtener disco inexistente devuelve 404."""
        response = requests.get(f"{BASE_URL}/albums/9999")

        assert response.status_code == 404
        assert "no encontrado" in response.json()["detail"].lower()


class TestGetAlbumsBeforeYear:
    """Tests E2E para obtener discos antes de un año (GET /albums/before/{year})."""

    @pytest.fixture(autouse=True)
    def setup_albums(self, clean_albums):
        """Crea discos de prueba para estos tests."""
        albums = [
            {
                "titulo": "Abbey Road",
                "artista": "The Beatles",
                "año_publicacion": 1969,
                "genero": "Rock",
            },
            {
                "titulo": "Thriller",
                "artista": "Michael Jackson",
                "año_publicacion": 1982,
                "genero": "Pop",
            },
            {
                "titulo": "Nevermind",
                "artista": "Nirvana",
                "año_publicacion": 1991,
                "genero": "Grunge",
            },
            {
                "titulo": "Random Access Memories",
                "artista": "Daft Punk",
                "año_publicacion": 2013,
                "genero": "Electronic",
            },
        ]
        for album in albums:
            requests.post(f"{BASE_URL}/albums", json=album)

    def test_get_albums_before_year(self):
        """Test E2E: obtener discos publicados antes de 1990."""
        response = requests.get(f"{BASE_URL}/albums/before/1990")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

        titles = [album["titulo"] for album in data]
        assert "Abbey Road" in titles
        assert "Thriller" in titles
        assert "Nevermind" not in titles

    def test_get_albums_before_year_exclusive(self):
        """Test E2E: el año es exclusivo (no incluye discos de ese año)."""
        response = requests.get(f"{BASE_URL}/albums/before/1982")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["titulo"] == "Abbey Road"

    def test_get_albums_before_year_no_results(self):
        """Test E2E: devuelve lista vacía si no hay discos anteriores."""
        response = requests.get(f"{BASE_URL}/albums/before/1960")

        assert response.status_code == 200
        assert response.json() == []

    def test_get_albums_before_year_all_results(self):
        """Test E2E: devuelve todos los discos si el año es futuro."""
        response = requests.get(f"{BASE_URL}/albums/before/2025")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 4

    def test_get_albums_before_year_invalid_too_low(self):
        """Test E2E: año menor a 1900 devuelve error 422."""
        response = requests.get(f"{BASE_URL}/albums/before/1800")

        assert response.status_code == 422

    def test_get_albums_before_year_invalid_too_high(self):
        """Test E2E: año mayor a 2100 devuelve error 422."""
        response = requests.get(f"{BASE_URL}/albums/before/2200")

        assert response.status_code == 422


class TestDeleteAlbums:
    """Tests E2E para eliminar discos."""

    def test_delete_all_albums(self):
        """Test E2E: eliminar todos los discos funciona correctamente."""
        # Crear disco
        album_data = {
            "titulo": "Test Album",
            "artista": "Test Artist",
            "año_publicacion": 2000,
            "genero": "Rock",
        }
        requests.post(f"{BASE_URL}/albums", json=album_data)

        # Verificar que existe
        assert len(requests.get(f"{BASE_URL}/albums").json()) == 1

        # Eliminar todos
        response = requests.delete(f"{BASE_URL}/albums")

        assert response.status_code == 200
        assert "eliminados" in response.json()["message"].lower()

        # Verificar que no hay discos
        assert len(requests.get(f"{BASE_URL}/albums").json()) == 0


class TestAPIDocumentation:
    """Tests E2E para verificar que la documentación está disponible."""

    def test_openapi_docs_available(self):
        """Test E2E: la documentación OpenAPI (Swagger) está disponible."""
        response = requests.get(f"{BASE_URL}/docs")

        # Swagger UI devuelve HTML
        assert response.status_code == 200

    def test_redoc_available(self):
        """Test E2E: la documentación ReDoc está disponible."""
        response = requests.get(f"{BASE_URL}/redoc")

        assert response.status_code == 200

    def test_openapi_json_available(self):
        """Test E2E: el esquema OpenAPI JSON está disponible."""
        response = requests.get(f"{BASE_URL}/openapi.json")

        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "paths" in data
