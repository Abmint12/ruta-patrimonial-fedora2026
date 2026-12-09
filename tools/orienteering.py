"""Orienteering Problem: maximizar interés sin pasar del tiempo disponible."""


def heuristica_voraz(candidatos: list[dict], minutos: int, tiempos) -> dict:
    """Mayor interés por minuto."""
    raise NotImplementedError


def fuerza_bruta(candidatos: list[dict], minutos: int, tiempos) -> dict:
    """Solución exacta sobre los 8-10 mejores candidatos."""
    raise NotImplementedError


def comparar(candidatos, minutos, tiempos) -> dict:
    """Devuelve ambas soluciones + tiempos de ejecución (va al README)."""
    raise NotImplementedError
