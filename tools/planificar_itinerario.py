
from datetime import datetime
from math import ceil

from langchain_core.tools import tool

from .dijkstra import cargar_grafo, matriz_tiempos
from .orienteering import comparar
from .cargar_atractivos import clasificar_tipo, convertir_horario
from .horarios import DIAS_SEMANA, obtener_hora_entrada
from .sesion import ULTIMO_PLAN

from .reglas_guia import (
    UMBRAL_INTERES,
    DURACION_MIN,
    COSTO_ENTRADA_USD,
    ALMUERZO_DESDE,
    ALMUERZO_HASTA,
    ALMUERZO_MIN,
    PANECILLO_TAXI_MIN,
    PANECILLO_TAXI_USD,
    PANECILLO_DESDE,
)

# Coordenadas de la Plaza de Santo Domingo.
SANTO_DOMINGO_LAT = -0.223559
SANTO_DOMINGO_LON = -78.512862


def formato_hora(minutos):
    """Convierte minutos desde medianoche en HH:MM."""

    total = ceil(minutos)
    horas = total // 60
    minutos_restantes = total % 60

    return f"{horas:02d}:{minutos_restantes:02d}"


def minutos_de_hora(hora):
    """Convierte HH:MM en minutos desde medianoche."""

    horas, minutos = map(int, hora.split(":"))
    return horas * 60 + minutos


def calcular_recorrido(
    orden,
    candidatos,
    tiempos,
    tiempos_inicio,
    minutos_inicio_dia,
    minutos_disponibles,
    fecha,
    detalles_inicio=None,
    detalles_traslados=None
):
    """
    Calcula el recorrido considerando caminatas, taxis,
    horarios, esperas y almuerzo.
    """

    tiempo_transcurrido = 0.0
    anterior = None
    almuerzo_realizado = False
    pasos = []
    costo_taxi = 0.0

    almuerzo_desde = minutos_de_hora(ALMUERZO_DESDE)
    almuerzo_hasta = minutos_de_hora(ALMUERZO_HASTA)

    for indice in orden:

        candidato = candidatos[indice]

        if anterior is None:
            traslado = tiempos_inicio[indice]
            detalle = (
                detalles_inicio[indice]
                if detalles_inicio else None
            )
        else:
            traslado = tiempos[anterior][indice]
            detalle = (
                detalles_traslados[anterior][indice]
                if detalles_traslados else None
            )

        if traslado == float("inf"):
            return None

        # Registrar el taxi antes de completar el traslado.
        if detalle and detalle.get("taxi"):

            inicio_taxi = (
                minutos_inicio_dia
                + tiempo_transcurrido
                + detalle["taxi_antes"]
            )

            fin_taxi = inicio_taxi + PANECILLO_TAXI_MIN

            pasos.append({
                "tipo": "taxi",
                "origen": detalle["origen"],
                "destino": detalle["destino"],
                "inicio": inicio_taxi,
                "fin": fin_taxi,
                "duracion": PANECILLO_TAXI_MIN,
                "costo": PANECILLO_TAXI_USD
            })

            costo_taxi += PANECILLO_TAXI_USD

        tiempo_transcurrido += traslado
        llegada = minutos_inicio_dia + tiempo_transcurrido

        if llegada >= 24 * 60:
            return None

        entrada = obtener_hora_entrada(
            candidato.get("horarios"),
            fecha,
            llegada,
            candidato["duracion_min"]
        )

        if entrada is None:
            return None

        # Almuerzo antes de una visita.
        if not almuerzo_realizado and entrada >= almuerzo_desde:

            inicio_almuerzo = max(
                almuerzo_desde,
                ceil(llegada)
            )

            fin_almuerzo = inicio_almuerzo + ALMUERZO_MIN

            if fin_almuerzo > almuerzo_hasta:
                return None

            pasos.append({
                "tipo": "almuerzo",
                "inicio": inicio_almuerzo,
                "fin": fin_almuerzo,
                "duracion": ALMUERZO_MIN
            })

            tiempo_transcurrido = (
                fin_almuerzo - minutos_inicio_dia
            )

            almuerzo_realizado = True

            entrada = obtener_hora_entrada(
                candidato.get("horarios"),
                fecha,
                fin_almuerzo,
                candidato["duracion_min"]
            )

            if entrada is None:
                return None

        espera = entrada - ceil(
            minutos_inicio_dia + tiempo_transcurrido
        )

        espera = max(0, espera)

        tiempo_transcurrido += espera

        llegada_real = (
            minutos_inicio_dia
            + tiempo_transcurrido
            - espera
        )

        salida = entrada + candidato["duracion_min"]

        pasos.append({
            "tipo": "visita",
            "nombre": candidato["nombre"],
            "llegada": llegada_real,
            "espera": espera,
            "entrada": entrada,
            "salida": salida,
            "duracion": candidato["duracion_min"],
            "indice": indice
        })

        tiempo_transcurrido = salida - minutos_inicio_dia

        # Almuerzo después de una visita.
        if not almuerzo_realizado and salida >= almuerzo_desde:

            inicio_almuerzo = max(
                almuerzo_desde,
                ceil(salida)
            )

            fin_almuerzo = inicio_almuerzo + ALMUERZO_MIN

            if fin_almuerzo > almuerzo_hasta:
                return None

            pasos.append({
                "tipo": "almuerzo",
                "inicio": inicio_almuerzo,
                "fin": fin_almuerzo,
                "duracion": ALMUERZO_MIN
            })

            tiempo_transcurrido = (
                fin_almuerzo - minutos_inicio_dia
            )

            almuerzo_realizado = True

        if tiempo_transcurrido > minutos_disponibles:
            return None

        anterior = indice

    if tiempo_transcurrido > minutos_disponibles:
        return None

    return {
        "pasos": pasos,
        "minutos_usados": round(tiempo_transcurrido, 2),
        "costo_taxi": round(costo_taxi, 2)
    }


@tool
def planificar_itinerario(
    inicio: dict,
    candidatos: list[dict],
    hora_inicio: str,
    minutos_disponibles: int,
    fecha: str
) -> str:
    """Calcula un itinerario turístico con Dijkstra y Orienteering."""

    descartados = []
    validos = []

    try:
        fecha_obj = datetime.strptime(fecha, "%Y-%m-%d")
        hora_obj = datetime.strptime(hora_inicio, "%H:%M")
    except (ValueError, TypeError):
        return "Error: utiliza fecha AAAA-MM-DD y hora HH:MM."

    if (
        not isinstance(minutos_disponibles, (int, float))
        or minutos_disponibles <= 0
    ):
        return "Error: los minutos disponibles deben ser mayores que cero."

    if not isinstance(inicio, dict):
        return "Error: el punto de inicio debe ser un diccionario."

    try:
        lat_inicio = float(inicio["lat"])
        lon_inicio = float(inicio["lon"])
    except (KeyError, ValueError, TypeError):
        return "Error: el inicio necesita coordenadas lat y lon válidas."

    if not candidatos:
        return "No se recibieron atractivos turísticos."

    tipos_validos = set(DURACION_MIN)

    # Validar los candidatos.
    for candidato in candidatos:

        nombre = candidato.get("nombre", "Lugar sin nombre")

        try:
            lat = float(candidato["lat"])
            lon = float(candidato["lon"])
            # Un lugar pedido por nombre (o por foto) llega sin `interes`:
            # el turista lo eligió, así que vale el máximo.
            interes = float(candidato.get("interes", 1.0))
        except (KeyError, ValueError, TypeError):
            descartados.append(
                f"{nombre}: faltan coordenadas o interés válido."
            )
            continue

        # La ficha localizada por nombre no trae `tipo`: se deduce del nombre.
        tipo = candidato.get("tipo") or clasificar_tipo(
            nombre, candidato.get("descripcion", "")
        )

        if tipo not in tipos_validos:
            descartados.append(
                f"{nombre}: tipo de atractivo no clasificado."
            )
            continue

        if interes < UMBRAL_INTERES:
            descartados.append(
                f"{nombre}: interés inferior a {UMBRAL_INTERES}."
            )
            continue

        try:
            duracion = float(
                candidato.get("duracion_min", DURACION_MIN[tipo])
            )
        except (ValueError, TypeError):
            descartados.append(
                f"{nombre}: duración no válida."
            )
            continue

        if duracion <= 0:
            descartados.append(
                f"{nombre}: duración no válida."
            )
            continue

        nuevo = dict(candidato)
        nuevo["lat"] = lat
        nuevo["lon"] = lon
        nuevo["interes"] = interes
        nuevo["duracion_min"] = duracion
        nuevo["tipo"] = tipo

        # La tool de Lugares entrega `horario` (texto de la ficha); aquí se estructura.
        if not nuevo.get("horarios") and nuevo.get("horario"):
            nuevo["horarios"] = convertir_horario(nuevo["horario"])

        nuevo.setdefault(
            "costo_entrada_usd",
            COSTO_ENTRADA_USD.get(tipo, 0.0)
        )

        validos.append(nuevo)

    if not validos:
        return (
            "No hay atractivos válidos para construir el itinerario.\n"
            + "\n".join(descartados)
        )

    # Crear una matriz que incluya:
    # 0 = punto de inicio
    # 1 = Plaza de Santo Domingo
    # 2 en adelante = atractivos turísticos.

    try:
        grafo = cargar_grafo()

        puntos = [
            (lat_inicio, lon_inicio),
            (SANTO_DOMINGO_LAT, SANTO_DOMINGO_LON)
        ] + [
            (c["lat"], c["lon"]) for c in validos
        ]

        matriz = matriz_tiempos(grafo, puntos)

    except Exception as error:
        return f"No se pudo calcular la red peatonal: {error}"

    cantidad = len(validos)
    tiempos_inicio = []
    detalles_inicio = []

    tiempos = [
        [float("inf")] * cantidad
        for _ in range(cantidad)
    ]

    detalles_traslados = [
        [None] * cantidad
        for _ in range(cantidad)
    ]

    # Calcular desde el punto de inicio hasta cada atractivo.
    for j, candidato in enumerate(validos):

        indice_destino = j + 2

        if candidato["tipo"] == "panecillo":

            caminata = matriz[0][1]

            traslado = (
                caminata + PANECILLO_TAXI_MIN
                if caminata != float("inf")
                else float("inf")
            )

            detalle = {
                "taxi": True,
                "taxi_antes": caminata,
                "origen": PANECILLO_DESDE,
                "destino": candidato["nombre"]
            }

        else:
            traslado = matriz[0][indice_destino]
            detalle = None

        tiempos_inicio.append(traslado)
        detalles_inicio.append(detalle)

    # Calcular desplazamientos entre atractivos.
    for i, origen in enumerate(validos):

        indice_origen = i + 2

        for j, destino in enumerate(validos):

            indice_destino = j + 2

            if i == j:
                tiempos[i][j] = 0
                continue

            if destino["tipo"] == "panecillo":

                caminata = matriz[indice_origen][1]

                if caminata != float("inf"):
                    tiempos[i][j] = (
                        caminata + PANECILLO_TAXI_MIN
                    )

                    detalles_traslados[i][j] = {
                        "taxi": True,
                        "taxi_antes": caminata,
                        "origen": PANECILLO_DESDE,
                        "destino": destino["nombre"]
                    }

            elif origen["tipo"] == "panecillo":

                caminata = matriz[1][indice_destino]

                if caminata != float("inf"):
                    tiempos[i][j] = (
                        PANECILLO_TAXI_MIN + caminata
                    )

                    detalles_traslados[i][j] = {
                        "taxi": True,
                        "taxi_antes": 0,
                        "origen": origen["nombre"],
                        "destino": PANECILLO_DESDE
                    }

            else:
                tiempos[i][j] = matriz[
                    indice_origen
                ][indice_destino]

    # Comprobar qué candidatos tienen una ruta posible.
    conectados = []

    for indice, candidato in enumerate(validos):

        if tiempos_inicio[indice] == float("inf"):
            descartados.append(
                f"{candidato['nombre']}: no existe una ruta "
                "disponible desde el inicio."
            )
        else:
            conectados.append((indice, candidato))

    if not conectados:
        return "No existen atractivos conectados al punto de inicio."

    indices = [i for i, candidato in conectados]
    seleccionables = [c for i, c in conectados]

    tiempos_filtrados = [
        [tiempos[i][j] for j in indices]
        for i in indices
    ]

    inicio_filtrado = [
        tiempos_inicio[i] for i in indices
    ]

    detalles_inicio_filtrados = [
        detalles_inicio[i] for i in indices
    ]

    detalles_filtrados = [
        [detalles_traslados[i][j] for j in indices]
        for i in indices
    ]

    minutos_inicio_dia = (
        hora_obj.hour * 60 + hora_obj.minute
    )

    def evaluar_orden(orden):
        return calcular_recorrido(
            orden,
            seleccionables,
            tiempos_filtrados,
            inicio_filtrado,
            minutos_inicio_dia,
            minutos_disponibles,
            fecha,
            detalles_inicio_filtrados,
            detalles_filtrados
        )

    def validar_orden_horarios(orden):
        """Valida horarios, almuerzo y museos consecutivos."""

        museos_grandes_seguidos = 0

        for indice in orden:

            candidato = seleccionables[indice]

            if candidato["tipo"] == "museo_grande":
                museos_grandes_seguidos += 1

                if museos_grandes_seguidos > 2:
                    return False
            else:
                museos_grandes_seguidos = 0

        return evaluar_orden(orden) is not None

    # Comparar los algoritmos.
    resultado = comparar(
        seleccionables,
        minutos_disponibles,
        tiempos_filtrados,
        inicio_filtrado,
        validar_orden_horarios
    )

    mejor = resultado["fuerza_bruta"]

    if not mejor["indices"]:
        return (
            "No se encontró una visita que cumpla el tiempo disponible "
            "y los horarios de apertura. Comprueba que los candidatos "
            "tengan horarios estructurados."
        )

    recorrido = evaluar_orden(mejor["indices"])

    if recorrido is None:
        return "Error: no se pudo reconstruir el itinerario."

    # Depuración temporal.

    # Construir el resultado.
    lineas = [
        "ITINERARIO TURÍSTICO",
        f"Fecha: {fecha} ({DIAS_SEMANA[fecha_obj.weekday()]})",
        f"Hora de inicio: {hora_obj.strftime('%H:%M')}",
        f"Punto de partida: {inicio.get('nombre', 'Punto de inicio')}",
        "",
        "VISITAS Y TRASLADOS:"
    ]

    interes_total = 0.0
    costo_entradas = 0.0

    for paso in recorrido["pasos"]:

        if paso["tipo"] == "almuerzo":
            lineas.append(
                f"- ALMUERZO | "
                f"Inicio: {formato_hora(paso['inicio'])} | "
                f"Fin: {formato_hora(paso['fin'])} | "
                f"Duración: {paso['duracion']} min"
            )
            continue

        if paso["tipo"] == "taxi":
            lineas.append(
                f"- TAXI | "
                f"Desde: {paso['origen']} | "
                f"Hasta: {paso['destino']} | "
                f"Inicio: {formato_hora(paso['inicio'])} | "
                f"Fin: {formato_hora(paso['fin'])} | "
                f"Duración: {paso['duracion']} min | "
                f"Costo: USD {paso['costo']:.2f}"
            )
            continue

        lineas.append(
            f"- {paso['nombre']} | "
            f"Llegada: {formato_hora(paso['llegada'])} | "
            f"Espera: {paso['espera']} min | "
            f"Entrada: {formato_hora(paso['entrada'])} | "
            f"Salida: {formato_hora(paso['salida'])} | "
            f"Visita: {paso['duracion']} min"
        )

        candidato = seleccionables[paso["indice"]]

        interes_total += candidato["interes"]
        costo_entradas += float(
            candidato["costo_entrada_usd"]
        )

    costo_taxi = recorrido["costo_taxi"]
    costo_total = costo_entradas + costo_taxi

    # Se guarda el plan real para que la reserva no acepte un itinerario inventado.
    ULTIMO_PLAN.clear()
    ULTIMO_PLAN.update(
        fecha=fecha,
        lugares=[p["nombre"] for p in recorrido["pasos"] if p["tipo"] == "visita"],
    )

    lineas.extend([
        "",
        f"Interés total: {round(interes_total, 3)}",
        f"Tiempo utilizado: {recorrido['minutos_usados']} minutos",
        f"Tiempo disponible: {minutos_disponibles} minutos",
        f"Costo de entradas: USD {costo_entradas:.2f}",
        f"Costo de taxis: USD {costo_taxi:.2f}",
        f"COSTO TOTAL: USD {costo_total:.2f}",
        "",
        "COMPARACIÓN DE ALGORITMOS:",
        f"Interés voraz: {resultado['voraz']['interes_total']}",
        f"Interés fuerza bruta: {resultado['fuerza_bruta']['interes_total']}",
        f"Diferencia de interés: {resultado['diferencia_interes']}",
        "",
        "CANDIDATOS DESCARTADOS:"
    ])

    lineas.extend(
        [f"- {motivo}" for motivo in descartados]
        or ["Ninguno."]
    )

    return "\n".join(lineas)
