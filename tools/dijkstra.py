"""Grafo peatonal + matriz de tiempos de caminata (Dijkstra)."""
GRAFO_PATH = "datos_mapa/grafo_centro_historico_walk.graphml"
VELOCIDAD_PLANA_KMH = 3.5   # guía operativa, sección 2
VELOCIDAD_PENDIENTE_KMH = 2.5


def cargar_grafo():
    """ox.load_graphml(GRAFO_PATH)"""
    raise NotImplementedError


def matriz_tiempos(G, puntos: list[tuple[float, float]]) -> list[list[float]]:
    """Nodo más cercano por punto (ox.distance.nearest_nodes) + Dijkstra -> minutos."""
    raise NotImplementedError
