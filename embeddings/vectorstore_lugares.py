"""Una ficha por documento. Las coordenadas se conservan como números."""

import json
import re
from pathlib import Path

from langchain_core.documents import Document

from .comun import RAIZ, indexar

RUTA_FICHAS = RAIZ / "datos_mapa/fichas_atractivos_turisticos.txt"
PERSIST_DIR = RAIZ / "chroma_db/lugares"
COLECCION = "lugares"
TOP_K = 5
CENTRO = "Centro Histórico"


def leer_fichas(ruta: Path = RUTA_FICHAS) -> list[dict]:
    """Lee los bloques del Geoportal sin completar campos opcionales ausentes."""
    fichas = []
    bloques = re.split(r"(?m)^---[ \t]*$", ruta.read_text(encoding="utf-8-sig"))
    for bloque in bloques[1:]:  # El primer bloque es la cabecera del archivo.
        if not bloque.strip():
            continue
        f = dict(linea.split(": ", 1) for linea in bloque.strip().splitlines() if ": " in linea)
        lat, lon = float(f["LATITUD"]), float(f["LONGITUD"])
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError(f"Coordenadas inválidas en {f['ID']}")
        fichas.append({
            "id": f["ID"],
            "nombre": f["Nombre"],
            "categoria": f["Categoría"],
            "descripcion": f["Descripción"],
            "parroquia": f["Parroquia"],
            "lat": lat,
            "lon": lon,
            "horario": f.get("Horario", ""),
            "mascotas": f.get("Admite mascotas", ""),
            "direccion": f.get("Dirección", ""),
        })
    return fichas


def _afinidad(lote, modelo):
    # La sección 5 pide comparar solo la descripción. Guardamos el vector
    # auxiliar en la misma ficha, sin duplicar documentos en Chroma.
    centro = [d for d in lote if d.metadata["parroquia"] == CENTRO]
    if centro:
        vectores = modelo.embed_documents([d.metadata["descripcion"] for d in centro])
        for d, v in zip(centro, vectores, strict=True):
            d.metadata["vector_descripcion"] = json.dumps(v)


def crear_vectorstore(modelo=None, carpeta=PERSIST_DIR):
    docs = [
        Document(page_content="\n".join([f["nombre"], f["categoria"], f["descripcion"]]),
                 metadata=f)
        for f in leer_fichas()
    ]
    return indexar(COLECCION, carpeta, docs, modelo, _afinidad)
