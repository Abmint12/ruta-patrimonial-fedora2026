"""Humo del entorno. Ejecutar desde la raíz:  python pruebas/verificar_entorno.py

Comprueba, de forma independiente, cada pieza que el resto del equipo da por hecha.
Los fallos de red/API no abortan las demás comprobaciones.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

resultados = []


def comprobar(nombre):
    def deco(fn):
        try:
            detalle = fn()
            resultados.append((nombre, True, detalle or ""))
        except Exception as e:  # noqa: BLE001
            resultados.append((nombre, False, f"{type(e).__name__}: {e}"))
        return fn
    return deco


@comprobar("Datos originales presentes")
def _():
    esperados = [
        "base_conocimiento/01_Guia_Operativa_Visitas_Centro_Historico.txt",
        "base_conocimiento/02_Recomendaciones_al_Visitante.txt",
        "datos_mapa/fichas_atractivos_turisticos.txt",
        "datos_mapa/grafo_centro_historico_walk.graphml",
        "imagenes/placa_compania_de_jesus.png",
    ]
    faltan = [p for p in esperados if not (RAIZ / p).exists()]
    assert not faltan, f"faltan: {faltan}"


@comprobar("Fichas: 117 atractivos con LATITUD/LONGITUD")
def _():
    txt = (RAIZ / "datos_mapa/fichas_atractivos_turisticos.txt").read_text(encoding="utf-8")
    n = 0
    for bloque in txt.split("---\n")[1:]:
        campos = dict(l.split(": ", 1) for l in bloque.strip().splitlines() if ": " in l)
        if "LATITUD" in campos and "LONGITUD" in campos:
            n += 1
    assert n == 117, f"se leyeron {n} fichas (esperadas 117)"
    return f"{n} fichas"


@comprobar("Grafo peatonal carga sin internet")
def _():
    import osmnx as ox
    G = ox.load_graphml(RAIZ / "datos_mapa/grafo_centro_historico_walk.graphml")
    return f"{G.number_of_nodes()} nodos, {G.number_of_edges()} tramos"


@comprobar("Fixtures JSON válidas")
def _():
    import json
    for f in (RAIZ / "pruebas/fixtures").glob("*.json"):
        json.loads(f.read_text(encoding="utf-8"))


@comprobar("GOOGLE_API_KEY configurada (.env)")
def _():
    from config import GOOGLE_API_KEY  # lanza ValueError si falta
    return f"clave de {len(GOOGLE_API_KEY)} caracteres"


@comprobar("Gemini LLM responde")
def _():
    from modelos import llm
    return llm.invoke("Responde solo con la palabra: ok").content


@comprobar("Gemini embeddings responden")
def _():
    from modelos import embeddings
    v = embeddings.embed_query("iglesia barroca")
    return f"vector de {len(v)} dimensiones"


@comprobar("Chroma disponible")
def _():
    import chromadb  # noqa: F401
    from langchain_chroma import Chroma  # noqa: F401


@comprobar("create_agent + InMemorySaver importables")
def _():
    from langchain.agents import create_agent  # noqa: F401
    from langgraph.checkpoint.memory import InMemorySaver  # noqa: F401


if __name__ == "__main__":
    for nombre, ok, detalle in resultados:
        print(f"[{'OK ' if ok else 'FALLO'}] {nombre}" + (f"  → {detalle}" if detalle else ""))
    sys.exit(0 if all(ok for _, ok, _ in resultados) else 1)
