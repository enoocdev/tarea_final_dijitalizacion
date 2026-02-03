"""
Tests unitarios para el servicio AlbumService.

Estos tests verifican la lógica de negocio sin necesidad de arrancar la API.
Se pueden ejecutar de forma aislada con: pytest tests/test_unit.py
"""

import pytest

from app.models import AlbumCreate
from app.services import AlbumService


class TestAlbumService:
    """Tests unitarios para AlbumService."""

    @pytest.fixture
    def service(self):
        """Fixture que proporciona una instancia limpia del servicio."""
        return AlbumService()

    @pytest.fixture
    def sample_album_data(self):
        """Fixture con datos de ejemplo para crear un disco."""
        return AlbumCreate(
            titulo="Thriller", artista="Michael Jackson", año_publicacion=1982, genero="Pop"
        )

    def test_create_album(self, service, sample_album_data):
        """Test: crear un disco devuelve el disco con ID asignado."""
        album = service.create_album(sample_album_data)

        assert album.id == 1
        assert album.titulo == "Thriller"
        assert album.artista == "Michael Jackson"
        assert album.año_publicacion == 1982
        assert album.genero == "Pop"

    def test_create_multiple_albums_increments_id(self, service):
        """Test: crear múltiples discos incrementa el ID correctamente."""
        album1 = service.create_album(
            AlbumCreate(titulo="Album 1", artista="Artista 1", año_publicacion=2000, genero="Rock")
        )
        album2 = service.create_album(
            AlbumCreate(titulo="Album 2", artista="Artista 2", año_publicacion=2010, genero="Jazz")
        )

        assert album1.id == 1
        assert album2.id == 2

    def test_get_all_albums_empty(self, service):
        """Test: obtener todos los discos cuando no hay ninguno."""
        albums = service.get_all_albums()
        assert albums == []

    def test_get_all_albums_with_data(self, service, sample_album_data):
        """Test: obtener todos los discos devuelve la lista correcta."""
        service.create_album(sample_album_data)

        albums = service.get_all_albums()

        assert len(albums) == 1
        assert albums[0].titulo == "Thriller"

    def test_get_album_by_id_existing(self, service, sample_album_data):
        """Test: obtener un disco existente por ID."""
        created = service.create_album(sample_album_data)

        album = service.get_album_by_id(created.id)

        assert album is not None
        assert album.id == created.id
        assert album.titulo == "Thriller"

    def test_get_album_by_id_not_found(self, service):
        """Test: obtener un disco que no existe devuelve None."""
        album = service.get_album_by_id(999)
        assert album is None

    def test_clear_albums(self, service, sample_album_data):
        """Test: limpiar discos elimina todos los datos."""
        service.create_album(sample_album_data)
        assert len(service.get_all_albums()) == 1

        service.clear_albums()

        assert len(service.get_all_albums()) == 0


class TestAlbumServicePublishedBefore:
    """Tests unitarios específicos para el método published_before."""

    @pytest.fixture
    def service_with_albums(self):
        """Fixture que proporciona un servicio con discos de prueba."""
        service = AlbumService()

        # Discos de diferentes décadas
        test_albums = [
            AlbumCreate(
                titulo="Abbey Road", artista="The Beatles", año_publicacion=1969, genero="Rock"
            ),
            AlbumCreate(
                titulo="Thriller", artista="Michael Jackson", año_publicacion=1982, genero="Pop"
            ),
            AlbumCreate(
                titulo="Nevermind", artista="Nirvana", año_publicacion=1991, genero="Grunge"
            ),
            AlbumCreate(
                titulo="Random Access Memories",
                artista="Daft Punk",
                año_publicacion=2013,
                genero="Electronic",
            ),
        ]

        for album_data in test_albums:
            service.create_album(album_data)

        return service

    def test_published_before_returns_correct_albums(self, service_with_albums):
        """Test: published_before devuelve solo discos anteriores al año dado."""
        albums = service_with_albums.published_before(1990)

        assert len(albums) == 2
        titles = [album.titulo for album in albums]
        assert "Abbey Road" in titles
        assert "Thriller" in titles
        assert "Nevermind" not in titles

    def test_published_before_excludes_same_year(self, service_with_albums):
        """Test: published_before excluye discos del mismo año (exclusivo)."""
        albums = service_with_albums.published_before(1982)

        assert len(albums) == 1
        assert albums[0].titulo == "Abbey Road"

    def test_published_before_returns_empty_when_no_match(self, service_with_albums):
        """Test: published_before devuelve lista vacía si no hay coincidencias."""
        albums = service_with_albums.published_before(1960)
        assert albums == []

    def test_published_before_returns_all_when_year_is_future(self, service_with_albums):
        """Test: published_before con año futuro devuelve todos los discos."""
        albums = service_with_albums.published_before(2025)
        assert len(albums) == 4

    def test_published_before_invalid_year_too_low(self, service_with_albums):
        """Test: published_before lanza ValueError si el año es menor a 1900."""
        with pytest.raises(ValueError) as exc_info:
            service_with_albums.published_before(1800)

        assert "1900" in str(exc_info.value)
        assert "2100" in str(exc_info.value)

    def test_published_before_invalid_year_too_high(self, service_with_albums):
        """Test: published_before lanza ValueError si el año es mayor a 2100."""
        with pytest.raises(ValueError) as exc_info:
            service_with_albums.published_before(2200)

        assert "1900" in str(exc_info.value)
        assert "2100" in str(exc_info.value)

    def test_published_before_boundary_year_1900(self, service_with_albums):
        """Test: published_before funciona con el año límite inferior (1900)."""
        albums = service_with_albums.published_before(1900)
        assert albums == []

    def test_published_before_boundary_year_2100(self, service_with_albums):
        """Test: published_before funciona con el año límite superior (2100)."""
        albums = service_with_albums.published_before(2100)
        assert len(albums) == 4


class TestAlbumCreateModel:
    """Tests unitarios para validación del modelo AlbumCreate."""

    def test_valid_album_create(self):
        """Test: crear modelo con datos válidos."""
        album = AlbumCreate(
            titulo="Test Album", artista="Test Artist", año_publicacion=2000, genero="Rock"
        )
        assert album.titulo == "Test Album"

    def test_album_create_year_validation_min(self):
        """Test: validación de año mínimo en AlbumCreate."""
        with pytest.raises(ValueError):
            AlbumCreate(
                titulo="Test",
                artista="Test",
                año_publicacion=1899,  # Menor que 1900
                genero="Rock",
            )

    def test_album_create_year_validation_max(self):
        """Test: validación de año máximo en AlbumCreate."""
        with pytest.raises(ValueError):
            AlbumCreate(
                titulo="Test",
                artista="Test",
                año_publicacion=2101,  # Mayor que 2100
                genero="Rock",
            )

    def test_album_create_empty_title_validation(self):
        """Test: validación de título vacío."""
        with pytest.raises(ValueError):
            AlbumCreate(titulo="", artista="Test", año_publicacion=2000, genero="Rock")
