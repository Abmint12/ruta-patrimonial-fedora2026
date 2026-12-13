"""Localización de fichas y recomendaciones según el contrato A del equipo."""

import json
import logging
import re
import unicodedata

import numpy as np
from langchain_core.tools import tool

from embeddings.vectorstore_lugares import CENTRO, TOP_K, crear_vectorstore
from tools.reglas_guia import COSTO_ENTRADA_USD, DURACION_MIN, UMBRAL_INTERES

SIN = "No tengo esa información"
MARGEN = 0.03
# Nombres alternativos documentados en la descripción de la propia ficha.
ALIAS = {
    "plaza independencia": "ATR-148",
    "teatro nacional sucre": "ATR-038",
}


def normal(texto):
    texto = unicodedata.normalize("NFD", texto.casefold())
    return " ".join(re.findall("[a-z0-9]+", texto.encode("ascii", "ignore").decode()))


def palabras(texto):
    omitir = {"de", "la", "el", "los", "las", "del", "estoy", "en", "cerca", "al", "junto", "a"}
    # La ficha ATR-031 escribe «Mueso» y la guía «Museo». Se conserva el original.
    return [p for p in normal(texto).replace("mueso", "museo").split() if p not in omitir]


def tipo_lugar(m):
    # Correspondencias de la sección 3 con los identificadores del Geoportal.
    codigo = m["id"]
    if codigo in {"ATR-004", "ATR-009", "ATR-018", "ATR-031", "ATR-211"}:
        return "museo_grande"
    if codigo in {"ATR-013", "ATR-016", "ATR-020", "ATR-024"}:
        return "museo_pequeno"
    if codigo == "ATR-008":
        return "panecillo"
    for prefijo in ("iglesia", "convento", "catedral", "plaza", "mercado", "basilica"):
        if normal(m["nombre"]).startswith(prefijo + " "):
            return "iglesia" if prefijo in ("convento", "catedral") else prefijo
    return "otro"


def _coincidencias(db, claves):
    """Prioriza el ID o nombre completo antes de comparar nombres parciales."""
    catalogo = db.get(include=["documents"])
    alias = ALIAS.get(" ".join(claves))
    exactas, parciales = [], []
    for codigo, texto in zip(catalogo["ids"], catalogo["documents"], strict=True):
        nombre = palabras(texto.splitlines()[0])
        if codigo == alias or claves == palabras(codigo) or claves == nombre:
            exactas.append(codigo)
        elif set(claves) <= set(nombre):
            parciales.append(codigo)
    return exactas or parciales


def localizar(db, nombre):
    claves = palabras(nombre)
    if not claves:
        return dict(ok=False, faltantes=["nombre"], mensaje="Indica un nombre más preciso.")

    ids = _coincidencias(db, claves)
    filtro = {"id": {"$in": ids}} if ids else None
    k = min(len(ids), TOP_K) if ids else TOP_K
    pares = db.similarity_search_with_score(nombre, k=k, filter=filtro)
    if not ids:
        # Una descripción libre puede sugerir fichas, pero nunca confirma por
        # sí sola un nombre ausente. El mercado menciona la Plaza de San
        # Francisco, por ejemplo, pero carecemos de una ficha de esa plaza.
        clases = {"plaza", "mercado", "iglesia", "teatro", "museo", "convento"}
        pares = [
            (d, dist) for d, dist in pares
            if len(claves) >= 2 and set(claves) <= set(palabras(d.metadata["descripcion"]))
            and (set(claves) & clases) <= set(palabras(d.metadata["nombre"]))
        ]
    if not pares:
        return dict(ok=False, faltantes=[], mensaje=SIN)
    if len(pares) > 1 or not ids:
        opciones = []
        for doc, distancia in pares:
            if not ids and distancia - pares[0][1] > MARGEN:
                break
            m = doc.metadata
            opciones.append({k: m[k] for k in ("id", "nombre", "parroquia")})
        mensaje = "¿Cuál de estos lugares buscas?" if len(opciones) > 1 else "¿Te refieres a este lugar?"
        return dict(ok=False, faltantes=["nombre"], mensaje=mensaje, opciones=opciones)

    doc, distancia = pares[0]
    ficha = {k: v for k, v in doc.metadata.items() if k != "vector_descripcion"}
    return dict(ok=True, lugar=ficha, similitud=1 - distancia,
                inicio={k: ficha[k] for k in ("nombre", "lat", "lon")})


def recomendar(db, gustos, excluir, movilidad_reducida, limite, culto, identificador=None):
    """Ordena por el coseno gustos ↔ descripción, sin confundirlo con distancia física."""
    plurales = {"museos", "iglesias", "plazas", "mercados", "conventos", "teatros", "basilicas"}
    vetos = [
        {p[:-1] if p in plurales else p for p in palabras(v)}
        for v in excluir
    ]
    q = np.asarray(db.embeddings.embed_query(gustos), dtype=float)
    norma_q = np.linalg.norm(q)
    candidatos = []
    sin_duracion = []
    fichas = db.get(ids=[identificador] if identificador else None,
                    where={"parroquia": CENTRO}, include=["metadatas"])
    for m in fichas["metadatas"]:
        zona = normal(f"{m['nombre']} {m['direccion']}")
        if movilidad_reducida and ("la ronda" in zona or "san juan" in zona):
            continue
        tipo = tipo_lugar(m)
        etiquetas = set(palabras(m["nombre"])) | set(tipo.split("_"))
        if any(v and v <= etiquetas for v in vetos):
            continue
        v = np.asarray(json.loads(m["vector_descripcion"]), dtype=float)
        divisor = norma_q * np.linalg.norm(v)
        if not divisor:
            continue
        interes = min(float(q @ v / divisor), 1.0)
        if interes < UMBRAL_INTERES:
            continue
        candidato = {k: m[k] for k in ("id", "nombre", "lat", "lon", "horario")}
        candidato.update(tipo=tipo, interes=interes)
        if tipo == "otro":
            # Una ficha puede ser relevante aunque la guía no defina su duración.
            sin_duracion.append({k: candidato[k] for k in ("id", "nombre", "interes")})
            continue
        costo = 0.0 if culto and m["id"] == "ATR-091" else COSTO_ENTRADA_USD[tipo]
        candidato.update(duracion_min=DURACION_MIN[tipo], costo_entrada_usd=costo)
        candidatos.append(candidato)
    for grupo in (candidatos, sin_duracion):
        grupo.sort(key=lambda c: (-c["interes"], c["id"]))
    hay_resultados = bool(candidatos or sin_duracion)
    return dict(ok=hay_resultados, candidatos=candidatos[:limite],
                sin_duracion=sin_duracion[:limite], faltantes=[],
                mensaje="" if hay_resultados else SIN)


def crear_agente_lugares(db=None):
    """Devuelve la tool de LangChain que consulta la colección de lugares."""
    if db is None:
        db = crear_vectorstore()

    @tool
    def lugares(nombre: str = "", gustos: str = "", excluir: list[str] | None = None,
                movilidad_reducida: bool = False, limite: int = TOP_K,
                catedral_en_culto: bool = False) -> str:
        """Usa nombre o ID para localizar, gustos positivos para recomendar o ambos para evaluar una ficha.
        Separa exclusiones en excluir, por ejemplo ['teatro']. Para rutas usa limite=10 y solo candidatos.
        Si hay opciones pide aclaración y vuelve a consultar por ID. Activa catedral_en_culto solo con culto confirmado."""
        try:
            nombre, gustos = nombre.strip(), gustos.strip()
            if not nombre and not gustos:
                res = dict(ok=False, faltantes=["nombre o gustos"], mensaje="Indica nombre o gustos.")
            elif not 1 <= limite <= 10:
                res = dict(ok=False, faltantes=["limite"], mensaje="Usa un límite entre 1 y 10.")
            elif nombre:
                res = localizar(db, nombre)
                if res["ok"] and gustos:
                    evaluacion = recomendar(db, gustos, excluir or [], movilidad_reducida,
                                            1, catedral_en_culto, res["lugar"]["id"])
                    res["candidatos"] = evaluacion["candidatos"]
                    if evaluacion["sin_duracion"]:
                        res["mensaje"] = "La guía no especifica la duración de esta visita."
                    elif not res["candidatos"]:
                        res["mensaje"] = "Ficha localizada, pero no cumple los filtros de la ruta."
            else:
                res = recomendar(db, gustos, excluir or [], movilidad_reducida,
                                 limite, catedral_en_culto)
            return json.dumps(res, ensure_ascii=False)
        except Exception as error:
            logging.warning("Lugares: %s", type(error).__name__)
            return json.dumps(dict(ok=False, faltantes=[], mensaje="No se pudieron consultar las fichas."),
                              ensure_ascii=False)

    return lugares
