
"""Carga, clasifica y prepara atractivos turísticos desde las fichas de Quito."""

from pathlib import Path
import re
import unicodedata

import osmnx as ox

from .reglas_guia import DURACION_MIN, UMBRAL_INTERES


RUTA_FICHAS = (
    Path(__file__).resolve().parent.parent
    / "datos_mapa"
    / "fichas_atractivos_turisticos.txt"
)

RUTA_GRAFO = (
    Path(__file__).resolve().parent.parent
    / "datos_mapa"
    / "grafo_centro_historico_walk.graphml"
)

DIAS = [
    "lunes", "martes", "miércoles", "jueves",
    "viernes", "sábado", "domingo"
]

DIAS_EQUIVALENTES = {
    "lunes": 0, "martes": 1, "miercoles": 2,
    "jueves": 3, "viernes": 4, "sabado": 5,
    "domingo": 6
}


def normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )


def extraer_campos(ficha):
    campos = {}

    for linea in ficha.splitlines():
        if ":" not in linea:
            continue

        clave, valor = linea.split(":", 1)
        campos[normalizar(clave.strip())] = valor.strip()

    return campos


def clasificar_tipo(nombre, descripcion=""):
    """Clasifica primero por el nombre para evitar falsos positivos."""

    nombre_n = normalizar(nombre)
    texto = normalizar(nombre + " " + descripcion)

    if "panecillo" in nombre_n:
        return "panecillo"

    if "basilica" in nombre_n:
        return "basilica"

    if "plaza" in nombre_n:
        return "plaza"

    if "mercado" in nombre_n:
        return "mercado"

    if "museo" in nombre_n:
        return "museo_pequeno"

    if any(p in nombre_n for p in ("iglesia", "catedral", "capilla", "convento")):
        return "iglesia"

    if "panecillo" in texto:
        return "panecillo"

    if "basilica" in texto:
        return "basilica"

    if "museo" in texto:
        return "museo_pequeno"

    if "mercado" in texto:
        return "mercado"

    if "plaza" in texto:
        return "plaza"

    if any(p in texto for p in ("iglesia", "catedral", "capilla")):
        return "iglesia"

    return None


def dias_del_horario(texto):
    """Obtiene los días mencionados en un horario."""

    texto = normalizar(texto)
    dias = set()

    patrones = [
        ("lunes", 0), ("martes", 1), ("miercoles", 2),
        ("jueves", 3), ("viernes", 4),
        ("sabado", 5), ("domingo", 6)
    ]

    for nombre, numero in patrones:
        if re.search(r"\b" + nombre + r"\b", texto):
            dias.add(numero)

    rangos = re.findall(
        r"(lunes|martes|miercoles|jueves|viernes|sabado|domingo)"
        r"\s+a\s+"
        r"(lunes|martes|miercoles|jueves|viernes|sabado|domingo)",
        texto
    )

    for primero, ultimo in rangos:
        inicio = DIAS_EQUIVALENTES[primero]
        fin = DIAS_EQUIVALENTES[ultimo]

        if inicio <= fin:
            dias.update(range(inicio, fin + 1))
        else:
            dias.update(range(inicio, 7))
            dias.update(range(0, fin + 1))

    if not dias and "todos los dias" in texto:
        dias = set(range(7))

    return dias


def convertir_horario(texto):
    """
    Convierte horarios sencillos en intervalos por día.
    Los horarios ambiguos o complejos quedan como None.
    """

    if not texto:
        return None

    normalizado = normalizar(texto)

    if any(frase in normalizado for frase in (
        "abren con eventos",
        "varian dependiendo",
        "bajo reserva",
        "previa cita",
        "con cita previa",
        "horario de misa",
    )):
        return None

    if "24 horas" in normalizado:
        return {
            dia: [("00:00", "23:59")]
            for dia in DIAS
        }

    horas = re.findall(
        r"(?<!\d)(\d{1,2})\s*(?::|h)\s*(\d{2})"
        r"\s*(?:a|hasta|-)\s*"
        r"(\d{1,2})\s*(?::|h)\s*(\d{2})(?!\d)",
        normalizado
    )

    # Por seguridad, no interpreta automáticamente varios intervalos.
    if len(horas) != 1:
        from .horarios_texto import convertir_horario_multiple
        return convertir_horario_multiple(texto)

    h1, m1, h2, m2 = map(int, horas[0])

    if h1 > 23 or h2 > 23 or m1 > 59 or m2 > 59:
        return Nonse

    apertura = f"{h1:02d}:{m1:02d}"
    cierre = f"{h2:02d}:{m2:02d}"

    if (h2 * 60 + m2) <= (h1 * 60 + m1):
        return None

    dias = dias_del_horario(normalizado)

    if not dias:
        return None

    return {
        DIAS[dia]: [(apertura, cierre)]
        for dia in sorted(dias)
    }


def distancia_al_grafo(G, lat, lon):
    """Calcula la distancia en metros al nodo más cercano."""

    nodo = ox.distance.nearest_nodes(G, X=lon, Y=lat)
    datos = G.nodes[nodo]

    return ox.distance.great_circle(
        lat, lon,
        datos["y"], datos["x"]
    )


def cargar_atractivos(solo_centro=True, distancia_maxima=250):
    """Lee las fichas y devuelve atractivos compatibles con el mapa."""

    if not RUTA_FICHAS.exists():
        raise FileNotFoundError(f"No se encontró: {RUTA_FICHAS}")

    texto = RUTA_FICHAS.read_text(encoding="utf-8")

    fichas = [
        ficha.strip()
        for ficha in texto.split("---")
        if "ID:" in ficha
    ]

    G = None

    if solo_centro:
        if not RUTA_GRAFO.exists():
            raise FileNotFoundError(f"No se encontró: {RUTA_GRAFO}")

        G = ox.load_graphml(RUTA_GRAFO)

    atractivos = []

    for ficha in fichas:
        campos = extraer_campos(ficha)

        try:
            lat = float(campos["latitud"])
            lon = float(campos["longitud"])
        except (KeyError, ValueError):
            continue

        nombre = campos.get("nombre", "Sin nombre")
        descripcion = campos.get("descripcion", "")
        tipo = clasificar_tipo(nombre, descripcion)

        horario_original = campos.get("horario", "")
        horarios = convertir_horario(horario_original)

        distancia = None

        if G is not None:
            distancia = distancia_al_grafo(G, lat, lon)

            if distancia > distancia_maxima:
                continue

        atractivos.append({
            "id": campos.get("id"),
            "nombre": nombre,
            "descripcion": descripcion,
            "categoria": campos.get("categoria"),
            "parroquia": campos.get("parroquia"),
            "direccion": campos.get("direccion"),
            "lat": lat,
            "lon": lon,
            "tipo": tipo,
            "duracion_min": DURACION_MIN.get(tipo),
            "horario_original": horario_original,
            "horarios": horarios,
            "distancia_grafo_m": (
                round(distancia, 2)
                if distancia is not None else None
            ),
        })

    return atractivos


def preparar_candidatos(atractivos, intereses):
    """
    Prepara candidatos para el planificador.

    Ejemplo:
    {"ATR-001": 0.85, "ATR-008": 0.92}
    """

    candidatos = []

    for atractivo in atractivos:
        tipo = atractivo.get("tipo")
        interes = intereses.get(atractivo.get("id"))

        if tipo not in DURACION_MIN:
            continue

        if atractivo.get("horarios") is None:
            continue

        if interes is None:
            continue

        try:
            interes = float(interes)
        except (ValueError, TypeError):
            continue

        if not UMBRAL_INTERES <= interes <= 1:
            continue

        candidato = dict(atractivo)
        candidato["interes"] = interes
        candidatos.append(candidato)

    return candidatos


if __name__ == "__main__":
    lugares = cargar_atractivos()

    print("FICHAS LEÍDAS:", len([
        f for f in RUTA_FICHAS.read_text(encoding="utf-8").split("---")
        if "ID:" in f
    ]))

    print("ATRACTIVOS COMPATIBLES CON EL GRAFO:", len(lugares))

    clasificados = sum(1 for lugar in lugares if lugar["tipo"])
    horarios_validos = sum(1 for lugar in lugares if lugar["horarios"])

    print("ATRACTIVOS CLASIFICADOS:", clasificados)
    print("HORARIOS INTERPRETADOS:", horarios_validos)
    print("HORARIOS PENDIENTES DE REVISIÓN:",
          len(lugares) - horarios_validos)

    for lugar in lugares:
        print(
            lugar["id"],
            "|", lugar["nombre"],
            "|", lugar["tipo"],
            "| Horario:", "OK" if lugar["horarios"] else "REVISAR"
        )
