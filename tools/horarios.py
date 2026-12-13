
"""Validación de horarios de atención de los atractivos turísticos."""

from datetime import datetime
from math import ceil


DIAS_SEMANA = {
    0: "lunes",
    1: "martes",
    2: "miércoles",
    3: "jueves",
    4: "viernes",
    5: "sábado",
    6: "domingo",
}


def convertir_hora(hora: str) -> int:
    """Convierte HH:MM en minutos desde medianoche."""

    try:
        valor = datetime.strptime(hora, "%H:%M")
        return valor.hour * 60 + valor.minute
    except (ValueError, TypeError):
        raise ValueError(
            f"Hora no válida: {hora}. Utiliza HH:MM."
        )


def obtener_dia(fecha: str) -> str:
    """Obtiene el día de la semana en español."""

    fecha_obj = datetime.strptime(fecha, "%Y-%m-%d")
    return DIAS_SEMANA[fecha_obj.weekday()]


def obtener_hora_entrada(
    horarios: dict,
    fecha: str,
    llegada_min: float,
    duracion_min: float
):
    """
    Calcula la hora de entrada considerando posibles esperas.

    Devuelve los minutos desde medianoche o None
    si no existe un horario que permita completar la visita.
    """

    if not isinstance(horarios, dict) or duracion_min <= 0:
        return None

    dia = obtener_dia(fecha)
    intervalos = horarios.get(dia)

    if not intervalos:
        return None

    llegada = ceil(llegada_min)

    for hora_apertura, hora_cierre in intervalos:
        apertura = convertir_hora(hora_apertura)
        cierre = convertir_hora(hora_cierre)

        entrada = max(llegada, apertura)
        salida = entrada + duracion_min

        if entrada < 24 * 60 and salida <= cierre:
            return entrada

    return None


def esta_abierto(
    horarios: dict,
    fecha: str,
    hora_llegada: str,
    duracion_min: int
) -> bool:
    """Comprueba si se puede realizar toda la visita al llegar."""

    llegada = convertir_hora(hora_llegada)

    entrada = obtener_hora_entrada(
        horarios, fecha, llegada, duracion_min
    )

    return entrada == llegada


def validar_horario(
    candidato: dict,
    fecha: str,
    hora_llegada: str
) -> tuple[bool, str]:
    """Valida el horario de un atractivo."""

    nombre = candidato.get("nombre", "Lugar sin nombre")
    horarios = candidato.get("horarios")
    duracion = candidato.get("duracion_min", 0)

    if not horarios:
        return False, f"{nombre}: no tiene horarios estructurados."

    try:
        llegada = convertir_hora(hora_llegada)
        entrada = obtener_hora_entrada(
            horarios, fecha, llegada, duracion
        )
    except (ValueError, TypeError) as error:
        return False, f"{nombre}: {error}"

    if entrada is None:
        return False, f"{nombre}: no hay horario disponible para la visita."

    if entrada > llegada:
        return True, (
            f"{nombre}: debe esperar {entrada - llegada} minutos."
        )

    return True, f"{nombre}: horario válido."
