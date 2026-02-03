"""API REST de Discos Musicales con FastAPI."""

from fastapi import FastAPI, HTTPException, Path

from app.models import Album, AlbumCreate, AlbumResponse
from app.services import album_service

app = FastAPI(
    title="API de Discos Musicales",
    description="API REST para gestionar una colección de discos musicales",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.get("/", tags=["Root"])
def root():
    """Endpoint raíz que devuelve información básica de la API."""
    return {
        "message": "Bienvenido a la API de Discos Musicales",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Endpoint de health check para verificar que la API está funcionando."""
    return {"status": "healthy"}


@app.post("/albums", response_model=AlbumResponse, status_code=201, tags=["Albums"])
def create_album(album: AlbumCreate):
    """
    Crea un nuevo disco musical.

    - **titulo**: Título del disco (obligatorio)
    - **artista**: Nombre del artista o banda (obligatorio)
    - **año_publicacion**: Año de publicación (1900-2100)
    - **genero**: Género musical (obligatorio)
    """
    created_album = album_service.create_album(album)
    return AlbumResponse(
        message="Disco creado exitosamente",
        album=created_album,
    )


@app.get("/albums", response_model=list[Album], tags=["Albums"])
def get_albums():
    """Obtiene todos los discos musicales."""
    return album_service.get_all_albums()


@app.get("/albums/{album_id}", response_model=Album, tags=["Albums"])
def get_album(album_id: int):
    """
    Obtiene un disco por su ID.

    - **album_id**: ID único del disco
    """
    album = album_service.get_album_by_id(album_id)
    if album is None:
        raise HTTPException(status_code=404, detail="Disco no encontrado")
    return album


@app.get("/albums/before/{year}", response_model=list[Album], tags=["Albums"])
def get_albums_before_year(
    year: int = Path(..., ge=1900, le=2100, description="Año límite (exclusivo)"),
):
    """
    Obtiene discos publicados antes de un año dado.

    Devuelve todos los discos cuyo año de publicación sea
    estrictamente menor que el año proporcionado.

    - **year**: Año límite (los discos devueltos serán anteriores a este año)
    """
    try:
        albums = album_service.published_before(year)
        return albums
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@app.delete("/albums", tags=["Albums"])
def delete_all_albums():
    """Elimina todos los discos (útil para tests)."""
    album_service.clear_albums()
    return {"message": "Todos los discos han sido eliminados"}
