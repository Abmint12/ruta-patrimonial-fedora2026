"""Colección Chroma #2: lugares (un chunk por ficha, coordenadas en la METADATA)."""
from pathlib import Path

RUTA_FICHAS = Path("datos_mapa/fichas_atractivos_turisticos.txt")
PERSIST_DIR = "chroma_db/lugares"
COLECCION = "lugares"
TOP_K = 5


def leer_fichas(ruta: Path = RUTA_FICHAS) -> list[dict]:
    """Parsea las fichas separadas por '---' (campos 'Clave: valor')."""
    raise NotImplementedError


def crear_vectorstore():
    """Texto embebido = Nombre + Categoría + Descripción.
    Metadata = id, nombre, lat, lon, horario, mascotas, dirección."""
    raise NotImplementedError
