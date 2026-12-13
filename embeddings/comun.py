"""Persistencia compartida, sin importar Gemini durante las pruebas locales."""

import hashlib
import json
from pathlib import Path

from langchain_chroma import Chroma

RAIZ = Path(__file__).resolve().parents[1]


def indexar(nombre, carpeta, documentos, modelo, preparar=None):
    """Reutiliza el índice para los mismos textos y modelo, incluso tras una interrupción."""
    if modelo is None:
        from modelos import embeddings

        modelo = embeddings
    ids = [d.metadata["id"] for d in documentos]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError(f"Datos vacíos o identificadores duplicados en {nombre}")

    contenido = [(d.page_content, d.metadata) for d in documentos]
    modelo_id = getattr(modelo, "model", type(modelo).__name__)
    dimensiones = getattr(modelo, "output_dimensionality", None)
    if hasattr(modelo, "prefijo_documento"):
        modelo_id = (modelo_id, modelo.prefijo_documento)
    datos = json.dumps([modelo_id, dimensiones, contenido], sort_keys=True)
    firma = hashlib.sha256(datos.encode()).hexdigest()[:16]
    db = Chroma(
        collection_name=nombre,
        embedding_function=modelo,
        persist_directory=str(Path(carpeta) / firma),
        collection_metadata={"hnsw:space": "cosine"},
    )
    existentes = set(db.get(include=[])["ids"])
    pendientes = [d for d in documentos if d.metadata["id"] not in existentes]
    for i in range(0, len(pendientes), 16):
        lote = pendientes[i:i + 16]
        if preparar:
            preparar(lote, modelo)
        db.add_documents(lote, ids=[d.metadata["id"] for d in lote])
    return db
