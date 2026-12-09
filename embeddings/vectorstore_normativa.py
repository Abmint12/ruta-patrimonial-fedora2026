"""Colección Chroma #1: normativa (chunk por sección numerada)."""
from pathlib import Path

RUTA_BASE = Path("base_conocimiento")
PERSIST_DIR = "chroma_db/normativa"
COLECCION = "normativa"
TOP_K = 3  # documentar en el README la comparación de al menos dos valores


def dividir_por_secciones(ruta_txt: Path) -> list[dict]:
    """Devuelve [{'texto': ..., 'metadata': {'archivo', 'seccion', 'titulo'}}]."""
    raise NotImplementedError


def crear_vectorstore():
    """Chroma con coseno: collection_metadata={'hnsw:space': 'cosine'}."""
    raise NotImplementedError
