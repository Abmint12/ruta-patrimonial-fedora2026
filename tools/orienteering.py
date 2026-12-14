
"""Orienteering Problem: maximizar el interés sin superar el tiempo disponible."""

from time import perf_counter


def _tiempo_entre(tiempos, origen, destino, cantidad):
    """Obtiene el tiempo entre dos candidatos."""

    if tiempos is None:
        return 0.0

    if len(tiempos) != cantidad:
        raise ValueError("La matriz debe tener una fila por candidato.")

    valor = float(tiempos[origen][destino])
    return valor


def _tiempo_desde_inicio(tiempos_inicio, indice):
    """Obtiene el traslado desde el punto de inicio a un candidato."""

    if tiempos_inicio is None:
        return 0.0

    return float(tiempos_inicio[indice])


def _evaluar_orden(
    orden,
    candidatos,
    minutos,
    tiempos,
    tiempos_inicio=None
):
    """Calcula el tiempo y el interés de un orden de visitas."""

    tiempo_total = 0.0
    interes_total = 0.0
    anterior = None

    for indice in orden:
        candidato = candidatos[indice]

        if anterior is None:
            traslado = _tiempo_desde_inicio(
                tiempos_inicio, indice
            )
        else:
            traslado = _tiempo_entre(
                tiempos, anterior, indice, len(candidatos)
            )

        if traslado == float("inf"):
            return None

        tiempo_total += traslado
        tiempo_total += float(candidato.get("duracion_min", 0))
        interes_total += float(candidato.get("interes", 0))
        anterior = indice

        if tiempo_total > minutos:
            return None

    return {
        "indices": list(orden),
        "orden": [
            candidatos[i].get("nombre", f"Lugar {i}")
            for i in orden
        ],
        "interes_total": round(interes_total, 3),
        "minutos_usados": round(tiempo_total, 2),
        "minutos_disponibles": minutos,
        "candidatos_seleccionados": len(orden),
    }


def heuristica_voraz(
    candidatos,
    minutos,
    tiempos,
    tiempos_inicio=None,
    validador_orden=None
):
    """Selecciona atractivos por interés/minuto respetando restricciones."""

    if minutos <= 0 or not candidatos:
        return _evaluar_orden(
            [], candidatos, max(0, minutos), tiempos, tiempos_inicio
        )

    pendientes = set(range(len(candidatos)))
    orden = []
    tiempo_total = 0.0
    interes_total = 0.0

    while pendientes:
        mejor = None
        mejor_ratio = -1

        for indice in pendientes:
            candidato = candidatos[indice]
            duracion = float(candidato.get("duracion_min", 0))
            interes = float(candidato.get("interes", 0))

            if duracion <= 0 or interes <= 0:
                continue

            if orden:
                traslado = _tiempo_entre(
                    tiempos, orden[-1], indice, len(candidatos)
                )
            else:
                traslado = _tiempo_desde_inicio(
                    tiempos_inicio, indice
                )

            if traslado == float("inf"):
                continue

            costo = duracion + traslado

            if tiempo_total + costo > minutos:
                continue

            orden_propuesto = orden + [indice]

            if (
                validador_orden is not None
                and not validador_orden(orden_propuesto)
            ):
                continue

            ratio = interes / costo

            if ratio > mejor_ratio:
                mejor_ratio = ratio
                mejor = indice

        if mejor is None:
            break

        if orden:
            traslado = _tiempo_entre(
                tiempos, orden[-1], mejor, len(candidatos)
            )
        else:
            traslado = _tiempo_desde_inicio(
                tiempos_inicio, mejor
            )

        candidato = candidatos[mejor]

        tiempo_total += traslado + float(candidato["duracion_min"])
        interes_total += float(candidato["interes"])
        orden.append(mejor)
        pendientes.remove(mejor)

    return {
        "indices": orden,
        "orden": [
            candidatos[i].get("nombre", f"Lugar {i}")
            for i in orden
        ],
        "interes_total": round(interes_total, 3),
        "minutos_usados": round(tiempo_total, 2),
        "minutos_disponibles": minutos,
        "candidatos_seleccionados": len(orden),
    }


def fuerza_bruta(
    candidatos,
    minutos,
    tiempos,
    tiempos_inicio=None,
    validador_orden=None
):
    """Busca la mejor combinación y orden entre los 10 candidatos principales."""

    if minutos <= 0 or not candidatos:
        return _evaluar_orden(
            [], candidatos, max(0, minutos), tiempos, tiempos_inicio
        )

    seleccion = sorted(
        range(len(candidatos)),
        key=lambda i: float(candidatos[i].get("interes", 0)),
        reverse=True,
    )[:10]

    mejor = _evaluar_orden(
        [], candidatos, minutos, tiempos, tiempos_inicio
    )

    def explorar(orden, pendientes, tiempo_actual, interes_actual):
        nonlocal mejor

        orden_valido = (
            not orden
            or validador_orden is None
            or validador_orden(orden)
        )

        if orden_valido and (
            interes_actual > mejor["interes_total"]
            or (
                round(interes_actual, 3) == mejor["interes_total"]
                and tiempo_actual < mejor["minutos_usados"]
            )
        ):
            mejor = {
                "indices": list(orden),
                "orden": [
                    candidatos[i].get("nombre", f"Lugar {i}")
                    for i in orden
                ],
                "interes_total": round(interes_actual, 3),
                "minutos_usados": round(tiempo_actual, 2),
                "minutos_disponibles": minutos,
                "candidatos_seleccionados": len(orden),
            }

        for indice in pendientes:
            candidato = candidatos[indice]
            duracion = float(candidato.get("duracion_min", 0))

            if duracion <= 0:
                continue

            if orden:
                traslado = _tiempo_entre(
                    tiempos, orden[-1], indice, len(candidatos)
                )
            else:
                traslado = _tiempo_desde_inicio(
                    tiempos_inicio, indice
                )

            if traslado == float("inf"):
                continue

            nuevo_tiempo = tiempo_actual + traslado + duracion

            if nuevo_tiempo > minutos:
                continue

            nuevo_interes = interes_actual + float(
                candidato.get("interes", 0)
            )

            restantes = [
                i for i in pendientes if i != indice
            ]

            explorar(
                orden + [indice],
                restantes,
                nuevo_tiempo,
                nuevo_interes,
            )

    explorar([], seleccion, 0.0, 0.0)

    return mejor


def comparar(
    candidatos,
    minutos,
    tiempos,
    tiempos_inicio=None,
    validador_orden=None
):
    """Compara ambos algoritmos aplicando las mismas restricciones."""

    inicio_voraz = perf_counter()

    voraz = heuristica_voraz(
        candidatos,
        minutos,
        tiempos,
        tiempos_inicio,
        validador_orden
    )

    tiempo_voraz = perf_counter() - inicio_voraz

    inicio_bruta = perf_counter()

    exacta = fuerza_bruta(
        candidatos,
        minutos,
        tiempos,
        tiempos_inicio,
        validador_orden
    )

    tiempo_bruta = perf_counter() - inicio_bruta

    return {
        "voraz": voraz,
        "fuerza_bruta": exacta,
        "tiempo_voraz_segundos": round(tiempo_voraz, 6),
        "tiempo_fuerza_bruta_segundos": round(tiempo_bruta, 6),
        "diferencia_interes": round(
            exacta["interes_total"] - voraz["interes_total"], 3
        ),
    }
