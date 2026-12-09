"""@tool de rutas. Firma exigida por el enunciado (sección 3)."""
from langchain_core.tools import tool


@tool
def planificar_itinerario(inicio: dict, candidatos: list[dict], hora_inicio: str,
                          minutos_disponibles: int, fecha: str) -> str:
    """Elige y ordena visitas maximizando el interés dentro del tiempo disponible.

    candidatos: [{"nombre","lat","lon","interes","duracion_min","horario"}, ...]
    Restricciones: horarios según el día, almuerzo 13:00-14:30 (45 min),
    máx. 2 museos grandes seguidos, El Panecillo en taxi.
    Devuelve: orden, llegada/salida, interés total, minutos usados, costo de
    entradas y candidatos descartados (con el motivo).
    """
    raise NotImplementedError
