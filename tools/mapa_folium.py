"""@tool de mapa: dibuja el itinerario en folium (bonus del enunciado) y guarda un HTML en salidas/."""
from __future__ import annotations

import json
from pathlib import Path

from langchain_core.tools import tool

RAIZ = Path(__file__).resolve().parent.parent
RUTA_MAPA = RAIZ / "salidas" / "mapa_itinerario.html"


def generar_mapa_html(paradas: list[dict], inicio: dict | None = None,
                      titulo: str = "Itinerario – Ruta Patrimonial", ruta_salida=None) -> dict:
    """paradas: [{"nombre","lat","lon","llegada"?,"salida"?,"id"?,"horario"?}] en orden de visita."""
    import folium

    validas = []
    for p in paradas or []:
        try:
            validas.append({**p, "lat": float(p["lat"]), "lon": float(p["lon"])})
        except (KeyError, TypeError, ValueError):
            continue
    if not validas:
        return {"ok": False, "faltantes": ["paradas"], "mensaje": "No hay paradas con lat y lon para dibujar."}

    puntos = []
    if inicio and "lat" in inicio and "lon" in inicio:
        puntos.append((float(inicio["lat"]), float(inicio["lon"])))
    puntos += [(p["lat"], p["lon"]) for p in validas]
    # Crear mapa con OpenStreetMap
    mapa = folium.Map(
        location=puntos[0],
        zoom_start=16,
        tiles=None,
        control_scale=True
    )

    # Capa oficial de OpenStreetMap
    folium.TileLayer(
        tiles="https://tile.openstreetmap.org/{z}/{x}/{y}.png",
        attr='© OpenStreetMap contributors',
        name="OpenStreetMap",
        overlay=False,
        control=True,
        show=True,
        **{"referrerPolicy": "strict-origin"}
    ).add_to(mapa)

    # Control de capas
    folium.LayerControl().add_to(mapa)


    if inicio and "lat" in inicio and "lon" in inicio:
        folium.Marker(puntos[0], tooltip=f"Inicio: {inicio.get('nombre', 'Punto de inicio')}",
                      icon=folium.Icon(color="green", icon="play")).add_to(mapa)
    for n, p in enumerate(validas, start=1):
        hora = f"{p.get('llegada', '')}–{p.get('salida', '')}".strip("–")
        ficha = f"<br>Ficha: {p['id']}" if p.get("id") else ""
        horario = f"<br>Horario: {p['horario']}" if p.get("horario") else ""
        folium.Marker(
            (p["lat"], p["lon"]),
            tooltip=f"{n}. {p['nombre']}",
            popup=folium.Popup(f"<b>{n}. {p['nombre']}</b><br>{hora}{ficha}{horario}", max_width=300),
            icon=folium.DivIcon(html=f'<div style="background:#b5121b;color:#fff;border-radius:50%;'
                                     f'width:26px;height:26px;line-height:26px;text-align:center;'
                                     f'font-weight:bold">{n}</div>'),
        ).add_to(mapa)
    folium.PolyLine(puntos, weight=4, opacity=0.8).add_to(mapa)   # líneas rectas entre paradas
    mapa.get_root().html.add_child(folium.Element(f"<h3 style='margin:8px'>{titulo}</h3>"))

    destino = Path(ruta_salida) if ruta_salida else RUTA_MAPA
    destino.parent.mkdir(parents=True, exist_ok=True)
    mapa.save(str(destino))
    return {"ok": True, "archivo": str(destino), "paradas": len(validas)}


@tool
def generar_mapa(paradas: list[dict], inicio: dict | None = None,
                 titulo: str = "Itinerario – Ruta Patrimonial") -> str:
    """Dibuja el itinerario ya calculado en un mapa HTML (folium). `paradas` va en orden de visita:
    [{"nombre","lat","lon","llegada":"HH:MM","salida":"HH:MM","id","horario"}]. `inicio` es
    {"nombre","lat","lon"}. Úsala solo después de planificar_itinerario, con las coordenadas de los candidatos."""
    return json.dumps(generar_mapa_html(paradas, inicio, titulo), ensure_ascii=False)