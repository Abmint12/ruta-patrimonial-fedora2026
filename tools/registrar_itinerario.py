from pathlib import Path
import json
from datetime import datetime

from langchain_core.tools import tool
from .reglas_guia import CAMPOS_RESERVA

RUTA_REGISTRO = (
    Path(__file__).resolve().parent.parent
    / "registros"
    / "registro_itinerarios.txt"
)


@tool
def registrar_itinerario(datos: dict) -> str:
    """Valida y guarda un itinerario turístico en el archivo de registros."""

    if not isinstance(datos, dict):
        return "Error: los datos deben enviarse como un diccionario."

    faltantes = [
        campo for campo in CAMPOS_RESERVA
        if campo not in datos or datos[campo] in (None, "", [])
    ]

    if faltantes:
        return "No se registró el itinerario. Faltan estos campos: " + ", ".join(faltantes)

    RUTA_REGISTRO.parent.mkdir(parents=True, exist_ok=True)

    registro = {
        "fecha_registro": datetime.now().isoformat(timespec="seconds"),
        **datos
    }

    with RUTA_REGISTRO.open("a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")

    return "Itinerario registrado correctamente."


if __name__ == "__main__":
    print(registrar_itinerario.invoke({"datos": {}}))
