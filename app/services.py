"""Servicios de lógica de negocio para la API de Discos Musicales."""

from app.models import Album, AlbumCreate


class AlbumService:
    """Servicio para gestionar la lógica de negocio de los discos."""

    def __init__(self):
        """Inicializa el servicio con almacenamiento en memoria."""
        self._albums: dict[int, Album] = {}
        self._next_id: int = 1

    def create_album(self, album_data: AlbumCreate) -> Album:
        """
        Crea un nuevo disco y lo almacena.

        Args:
            album_data: Datos del disco a crear.

        Returns:
            El disco creado con su ID asignado.
        """
        album = Album(id=self._next_id, **album_data.model_dump())
        self._albums[self._next_id] = album
        self._next_id += 1
        return album

    def get_all_albums(self) -> list[Album]:
        """
        Obtiene todos los discos almacenados.

        Returns:
            Lista de todos los discos.
        """
        return list(self._albums.values())

    def get_album_by_id(self, album_id: int) -> Album | None:
        """
        Obtiene un disco por su ID.

        Args:
            album_id: ID del disco a buscar.

        Returns:
            El disco si existe, None en caso contrario.
        """
        return self._albums.get(album_id)

    def published_before(self, year: int) -> list[Album]:
        """
        Recupera discos publicados antes de un año dado.

        Esta es la lógica de negocio principal que incluye:
        - Comparación de años
        - Validación de rangos

        Args:
            year: Año límite (exclusivo). Se devuelven discos
                  publicados estrictamente antes de este año.

        Returns:
            Lista de discos publicados antes del año indicado.

        Raises:
            ValueError: Si el año está fuera del rango válido (1900-2100).
        """
        # Validación de rango
        if year < 1900 or year > 2100:
            raise ValueError(f"El año debe estar entre 1900 y 2100. Recibido: {year}")

        # Comparación de fechas/años
        return [album for album in self._albums.values() if album.año_publicacion < year]

    def clear_albums(self) -> None:
        """Limpia todos los discos (útil para tests)."""
        self._albums.clear()
        self._next_id = 1


# Instancia global del servicio (almacenamiento en memoria)
album_service = AlbumService()
