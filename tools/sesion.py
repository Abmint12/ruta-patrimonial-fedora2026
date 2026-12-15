"""Estado de la conversación que el LLM no puede inventar (lo llena el código, no el modelo).

main.py guarda aquí lo que escribe el turista y planificar_itinerario guarda su último
resultado. registrar_itinerario lo usa como sistema de control antes de reservar.
"""
MENSAJES_TURISTA: list[str] = []
ULTIMO_PLAN: dict = {}