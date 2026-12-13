"""Una sección numerada por documento, con su referencia bibliográfica."""

import re
from pathlib import Path

from langchain_core.documents import Document

from .comun import RAIZ, indexar

RUTA_BASE = RAIZ / "base_conocimiento"
PERSIST_DIR = RAIZ / "chroma_db/normativa"
COLECCION = "normativa"
TOP_K = 3


def dividir_por_secciones(ruta_txt: Path) -> list[dict]:
    """Conserva título y viñetas juntos y omite el preámbulo de cada archivo."""
    texto = ruta_txt.read_text(encoding="utf-8-sig")
    partes = []
    for bloque in re.split(r"(?m)(?=^\d+\.[ \t]+)", texto)[1:]:
        numero, titulo = bloque.splitlines()[0].split(".", 1)
        metadata = {
            "archivo": ruta_txt.name,
            "seccion": int(numero),
            "titulo": titulo.strip(),
            "id": f"{ruta_txt.stem}-{numero}",
        }
        partes.append({"texto": bloque.strip(), "metadata": metadata})
    if not partes:
        raise ValueError(f"No hay secciones numeradas en {ruta_txt.name}")
    return partes


def crear_vectorstore(modelo=None, carpeta=PERSIST_DIR):
    docs = [
        Document(page_content=s["texto"], metadata=s["metadata"])
        for ruta in sorted(RUTA_BASE.glob("*.txt"))
        for s in dividir_por_secciones(ruta)
    ]
    return indexar(COLECCION, carpeta, docs, modelo)
