"""Convierte horarios en texto libre de las fichas en intervalos por día.

Complementa `convertir_horario` (un solo intervalo) con fichas de varios tramos, por ejemplo:
    "Lunes a jueves de 9:30 a 18h30, Viernes de 9h30 a 17:30, Sábados y feriados de 9:30 a 16:00"
    "De lunes a sábado de: 09h00 a 13h00, 14h00 a 17h00. Domingo de: 09h00 a 13h00."

Criterio de seguridad (igual que el resto del proyecto): si el texto es ambiguo, el resultado
es None y la tool de rutas lo trata como "horario desconocido" en lugar de suponer que abre.
"""
import re
import unicodedata

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
_ORDEN = {"lunes": 0, "martes": 1, "miercoles": 2, "jueves": 3,
          "viernes": 4, "sabado": 5, "domingo": 6}
_DIA = r"(lunes|martes|miercoles|jueves|viernes|sabados?|domingos?)"

_INTERVALO = re.compile(
    r"(?<!\d)(\d{1,2})\s*(?::|h)\s*(\d{2})\s*(?:a|hasta|-)\s*(\d{1,2})\s*(?::|h)\s*(\d{2})(?!\d)"
)
# Textos que indican horario no determinable (no es una franja fija de apertura).
_NO_DETERMINABLE = (
    "eventos", "varian", "bajo reserv", "previa cita", "con cita previa", "misa",
    "eucarist", "activaciones", "solo en diciembre", "abre solo",
)


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _clave(nombre: str) -> int:
    return _ORDEN[nombre.rstrip("s") if nombre.startswith(("sabado", "domingo")) else nombre]


def _dias_del_tramo(texto: str) -> set[int]:
    """Días que nombra el texto que precede a un intervalo horario."""
    dias: set[int] = set()
    # El texto anterior puede arrastrar un "último ingreso 15:30": se descarta.
    texto = re.sub(r"ultim\w+\s+\w+\s+(?:a las\s+)?\d{1,2}\s*(?::|h)\s*\d{2}", " ", texto)
    for primero, ultimo in re.findall(_DIA + r"\s+a\s+" + _DIA, texto):
        i, f = _clave(primero), _clave(ultimo)
        dias.update(range(i, f + 1) if i <= f else list(range(i, 7)) + list(range(0, f + 1)))
    sin_rangos = re.sub(_DIA + r"\s+a\s+" + _DIA, " ", texto)
    dias.update(_clave(d) for d in re.findall(_DIA, sin_rangos))
    if "fines de semana" in texto or "fin de semana" in texto:
        dias.update({5, 6})
    if "todos los dias" in texto:
        dias.update(range(7))
    return dias


def convertir_horario_multiple(texto):
    """{día: [(apertura, cierre), ...]} o None si no se puede interpretar sin ambigüedad."""
    if not texto:
        return None
    norm = _normalizar(texto)
    if any(frase in norm for frase in _NO_DETERMINABLE):
        return None
    intervalos = list(_INTERVALO.finditer(norm))
    if not intervalos:
        return None

    resultado: dict[int, list[tuple[str, str]]] = {}
    dias_tramo: set[int] = set()
    anterior_fin = 0
    for n, m in enumerate(intervalos):
        h1, m1, h2, m2 = map(int, m.groups())
        if h1 > 23 or h2 > 23 or m1 > 59 or m2 > 59 or h2 * 60 + m2 <= h1 * 60 + m1:
            return None
        previo = norm[anterior_fin:m.start()]
        nuevos = _dias_del_tramo(previo)
        if nuevos:                                 # tramo de días nuevo
            if any(d in resultado for d in nuevos):
                return None                        # un día con dos tramos distintos: ambiguo
            dias_tramo = nuevos
        elif n == 0:
            return None                            # horas sin días: no se asume "todos los días"
        for d in dias_tramo:
            resultado.setdefault(d, []).append((f"{h1:02d}:{m1:02d}", f"{h2:02d}:{m2:02d}"))
        anterior_fin = m.end()
    return {DIAS[d]: resultado[d] for d in sorted(resultado)}