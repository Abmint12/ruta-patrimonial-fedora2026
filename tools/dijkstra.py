"""Grafo peatonal y matriz de tiempos mediante Dijkstra."""

from pathlib import Path
import osmnx as ox
import networkx as nx

from .reglas_guia import VELOCIDAD_PLANA_KMH


GRAFO_PATH = (
    Path(__file__).resolve().parent.parent
    / "datos_mapa"
    / "grafo_centro_historico_walk.graphml"
)


def cargar_grafo():
    """Carga el grafo y calcula los tiempos de caminata."""

    if not GRAFO_PATH.exists():
        raise FileNotFoundError(f"No se encontró: {GRAFO_PATH}")

    G = ox.load_graphml(GRAFO_PATH)

    for u, v, key, datos in G.edges(keys=True, data=True):
        distancia = float(datos["length"])
        tiempo = (distancia / 1000) / VELOCIDAD_PLANA_KMH * 60
        datos["tiempo_min"] = tiempo

    return G


def matriz_tiempos(G, puntos: list[tuple[float, float]]) -> list[list[float]]:
    """Calcula los tiempos entre los atractivos turísticos."""

    if not puntos:
        return []

    nodos = [
        ox.distance.nearest_nodes(G, X=lon, Y=lat)
        for lat, lon in puntos
    ]

    matriz = []

    for origen in nodos:
        tiempos = nx.single_source_dijkstra_path_length(
            G, origen, weight="tiempo_min"
        )

        fila = [
            round(tiempos.get(destino, float("inf")), 2)
            for destino in nodos
        ]

        matriz.append(fila)

    return matriz
