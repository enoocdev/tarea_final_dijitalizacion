"""Modelos Pydantic para la API de Discos Musicales."""

from pydantic import BaseModel, Field


class AlbumCreate(BaseModel):
    """Modelo para crear un nuevo disco."""

    titulo: str = Field(..., min_length=1, max_length=200, description="Título del disco")
    artista: str = Field(..., min_length=1, max_length=100, description="Nombre del artista")
    año_publicacion: int = Field(..., ge=1900, le=2100, description="Año de publicación")
    genero: str = Field(..., min_length=1, max_length=50, description="Género musical")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "titulo": "Thriller",
                    "artista": "Michael Jackson",
                    "año_publicacion": 1982,
                    "genero": "Pop",
                }
            ]
        }
    }


class Album(AlbumCreate):
    """Modelo completo de un disco con ID."""

    id: int = Field(..., description="Identificador único del disco")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    "titulo": "Thriller",
                    "artista": "Michael Jackson",
                    "año_publicacion": 1982,
                    "genero": "Pop",
                }
            ]
        }
    }


class AlbumResponse(BaseModel):
    """Modelo de respuesta para operaciones con discos."""

    message: str
    album: Album
