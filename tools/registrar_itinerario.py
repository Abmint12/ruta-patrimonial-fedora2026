"""@tool de acción: reserva en registros/registro_itinerarios.txt con validación."""
from langchain_core.tools import tool

# Guía operativa, sección 9
CAMPOS_OBLIGATORIOS = [
    "nombre_turista", "fecha", "hora_inicio", "punto_inicio", "num_personas",
    "lugares_en_orden", "duracion_total", "costo_total_entradas",
]
RUTA_REGISTRO = "registros/registro_itinerarios.txt"


@tool
def registrar_itinerario(datos: dict) -> str:
    """Reserva el itinerario. Si falta un campo obligatorio NO registra y
    devuelve la lista de lo que falta."""
    raise NotImplementedError
