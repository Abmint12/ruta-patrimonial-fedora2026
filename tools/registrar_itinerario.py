"""@tool de acción: reserva en registros/registro_itinerarios.txt con validación (contrato D)."""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path

from langchain_core.tools import tool

from tools.reglas_guia import CAMPOS_RESERVA
from tools.sesion import MENSAJES_TURISTA, ULTIMO_PLAN

# Guía operativa, sección 9 (fuente única: tools/reglas_guia.py)
CAMPOS_OBLIGATORIOS = CAMPOS_RESERVA
RAIZ = Path(__file__).resolve().parent.parent
RUTA_REGISTRO = RAIZ / "registros" / "registro_itinerarios.txt"


def _vacio(v) -> bool:
    return v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, (list, dict)) and not v)


def _lugar_con_hora(x) -> str | None:
    """Acepta "10:05 Catedral" o {"llegada": "10:05", "nombre": "Catedral"}."""
    if isinstance(x, dict) and x.get("llegada") and x.get("nombre"):
        x = f"{x['llegada']} {x['nombre']}"
    if isinstance(x, str) and re.match(r"^\d{1,2}:\d{2}\s+\S", x.strip()):
        return x.strip()
    return None

_NUMEROS = {1: "una?|uno", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco",
            6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez"}


def _normal(texto: str) -> str:
    texto = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _personas_dichas(n, mensajes: list[str]) -> bool:
    """True solo si el turista escribió el número de personas (el LLM no puede suponerlo)."""
    try:
        n = int(n)
    except (TypeError, ValueError):
        return False
    num = rf"(?:{n}|{_NUMEROS.get(n, str(n))})"
    patrones = [
        rf"\b{num}\s+(?:personas?|adultos?|turistas?|viajeros?)\b",
        rf"\bsomos\s+{num}\b",
        rf"^\s*{num}\s*\.?\s*$",                     # respuesta corta: "2"
    ]
    if n == 1:
        patrones.append(r"\b(?:solo yo|voy sol[oa]|una persona|yo solo|yo sola)\b")
    return any(re.search(p, _normal(m)) for m in mensajes for p in patrones)


def _controles_conversacion(datos: dict, faltantes: list[str]) -> None:
    """Solo con main.py en marcha: los datos deben venir del turista y del planificador."""
    if not MENSAJES_TURISTA:
        return
    if "num_personas" not in faltantes and not _personas_dichas(datos.get("num_personas"), MENSAJES_TURISTA):
        faltantes.append("num_personas")
    nombre = _normal(datos.get("nombre_turista", ""))
    if "nombre_turista" not in faltantes and nombre not in _normal(" ".join(MENSAJES_TURISTA)):
        faltantes.append("nombre_turista")
    if not ULTIMO_PLAN:
        faltantes.append("itinerario_calculado")      # no se usó planificar_itinerario
    elif "lugares_en_orden" not in faltantes:
        planificados = {_normal(x) for x in ULTIMO_PLAN["lugares"]}
        for x in datos["lugares_en_orden"]:
            lugar = _normal(_lugar_con_hora(x).split(" ", 1)[1])
            if lugar not in planificados and lugar != _normal(datos.get("punto_inicio", "")):
                faltantes.append("lugares_en_orden")  # lugar que no salió del planificador
                break

def validar(datos: dict) -> list[str]:
    """Sistema de control: lista de campos que faltan o no son válidos."""
    faltantes = [c for c in CAMPOS_OBLIGATORIOS if _vacio(datos.get(c))]
    if "fecha" not in faltantes and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(datos["fecha"]).strip()):
        faltantes.append("fecha")                  # una reserva necesita la fecha exacta
    if "hora_inicio" not in faltantes and not re.fullmatch(r"\d{1,2}:\d{2}", str(datos["hora_inicio"]).strip()):
        faltantes.append("hora_inicio")
    if "num_personas" not in faltantes:
        try:
            if int(datos["num_personas"]) <= 0:
                faltantes.append("num_personas")
        except (TypeError, ValueError):
            faltantes.append("num_personas")
    if "lugares_en_orden" not in faltantes:
        if not isinstance(datos["lugares_en_orden"], list) or \
                not all(_lugar_con_hora(x) for x in datos["lugares_en_orden"]):
            faltantes.append("lugares_en_orden")   # cada lugar con su hora estimada de llegada
    if "duracion_total_min" not in faltantes:
        try:
            if float(datos["duracion_total_min"]) <= 0:
                faltantes.append("duracion_total_min")
        except (TypeError, ValueError):
            faltantes.append("duracion_total_min")
    if "costo_total_entradas_usd" not in faltantes:
        try:
            if float(datos["costo_total_entradas_usd"]) < 0:   # 0 es válido (todo gratis)
                faltantes.append("costo_total_entradas_usd")
        except (TypeError, ValueError):
            faltantes.append("costo_total_entradas_usd")
    _controles_conversacion(datos, faltantes)
    return list(dict.fromkeys(faltantes))


def _siguiente_codigo() -> str:
    if not RUTA_REGISTRO.exists():
        return "RP-0001"
    n = sum(1 for l in RUTA_REGISTRO.read_text(encoding="utf-8").splitlines() if l.strip())
    return f"RP-{n + 1:04d}"


def registrar(datos: dict) -> dict:
    faltantes = validar(datos or {})
    if faltantes:
        return {"ok": False, "registrado": False, "faltantes": faltantes,
                "mensaje": "No se reservó el itinerario. Falta o no es válido: " + ", ".join(faltantes) + "."}
    codigo = _siguiente_codigo()
    lugares = " > ".join(_lugar_con_hora(x) for x in datos["lugares_en_orden"])
    linea = (f"{codigo} | registrado {datetime.now():%Y-%m-%d %H:%M} | {datos['nombre_turista']} | "
             f"{datos['fecha']} {datos['hora_inicio']} | inicio: {datos['punto_inicio']} | "
             f"personas: {int(datos['num_personas'])} | lugares: {lugares} | "
             f"duración: {int(float(datos['duracion_total_min']))} min | "
             f"entradas: USD {float(datos['costo_total_entradas_usd']):.2f}")
    RUTA_REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    with open(RUTA_REGISTRO, "a", encoding="utf-8") as f:
        f.write(linea + "\n")
    return {"ok": True, "registrado": True, "codigo": codigo, "linea": linea}


@tool
def registrar_itinerario(datos: dict) -> str:
    """Reserva el itinerario. `datos` debe traer TODOS estos campos (Guía Operativa, sección 9):
    nombre_turista, fecha (YYYY-MM-DD), hora_inicio (HH:MM), punto_inicio, num_personas,
    lugares_en_orden (lista "HH:MM Nombre" con la hora estimada de llegada), duracion_total_min
    y costo_total_entradas_usd (puede ser 0). Si falta un campo obligatorio NO registra y
    devuelve la lista de lo que falta."""
    return json.dumps(registrar(datos), ensure_ascii=False)