"""Pruebas sin API ni red de las tools del equipo (horarios, rutas, reserva y mapa).

    python -m unittest -v pruebas.test_herramientas
"""
import json
import tempfile
import unittest
from pathlib import Path

from tools import registrar_itinerario as reg
from tools.cargar_atractivos import convertir_horario
from tools.mapa_folium import generar_mapa_html
from tools.planificar_itinerario import planificar_itinerario

RAIZ = Path(__file__).resolve().parent.parent
FIXTURE = json.loads((RAIZ / "pruebas" / "fixtures" / "candidatos_ejemplo.json").read_text(encoding="utf-8"))

COMPANIA = ("Lunes a jueves de 9:30 a 18h30, Viernes de 9h30 a 17:30, "
            "Sábados y feriados de 9:30 a 16:00 y Domingos de 12:30 a 16:15.")


def itinerario(fecha):
    return planificar_itinerario.invoke(dict(
        inicio=FIXTURE["inicio"], candidatos=FIXTURE["candidatos"], hora_inicio=FIXTURE["hora_inicio"],
        minutos_disponibles=FIXTURE["minutos_disponibles"], fecha=fecha))


class Horarios(unittest.TestCase):
    def test_varios_tramos(self):
        h = convertir_horario(COMPANIA)
        self.assertEqual(h["viernes"], [("09:30", "17:30")])
        self.assertEqual(h["domingo"], [("12:30", "16:15")])
        self.assertEqual(len(h), 7)

    def test_tramo_partido_con_almuerzo(self):
        h = convertir_horario("De lunes a sábado de: 09h00 a 13h00, 14h00 a 17h00. Domingo de: 09h00 a 13h00.")
        self.assertEqual(h["lunes"], [("09:00", "13:00"), ("14:00", "17:00")])
        self.assertEqual(h["domingo"], [("09:00", "13:00")])

    def test_ultimo_ingreso_no_confunde(self):
        h = convertir_horario("Miércoles a viernes 09:00 a 16:00 último ingreso 15:30 "
                              "Sábados y domingos, de 10:00 a 17:00 último ingreso 16:30")
        self.assertEqual(h["sábado"], [("10:00", "17:00")])
        self.assertNotIn("lunes", h)

    def test_ambiguos_o_sin_horario_fijo_son_none(self):
        for texto in ("Abren con eventos programados", "Varían dependiendo de la función a presentarse",
                      "Torres Lunes a domingo 09:00 a 17:00 Iglesia - Lunes a domingo: 07:00 a 19:00.",
                      "09h00 a 17h00 Último grupo ingresa a las 16:30.", None):
            self.assertIsNone(convertir_horario(texto), texto)


class Rutas(unittest.TestCase):
    def test_miercoles_incluye_museo_y_lunes_no(self):
        miercoles, lunes = itinerario("2026-12-09"), itinerario("2026-12-14")
        self.assertIn("Casa Museo María Augusta Urrutia", miercoles)
        self.assertNotIn("Casa Museo María Augusta Urrutia", lunes)

    def test_respeta_tiempo_y_almuerzo(self):
        texto = itinerario("2026-12-09")
        self.assertIn("ALMUERZO", texto)
        usado = int(texto.split("Tiempo utilizado: ")[1].split(" ")[0].split(".")[0])
        self.assertLessEqual(usado, FIXTURE["minutos_disponibles"])


class Reserva(unittest.TestCase):
    DATOS = dict(nombre_turista="Ana", fecha="2026-12-09", hora_inicio="10:00", punto_inicio="Plaza Grande",
                 num_personas=2, lugares_en_orden=["10:01 Catedral Metropolitana de Quito"],
                 duracion_total_min=120, costo_total_entradas_usd=0)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original = reg.RUTA_REGISTRO
        reg.RUTA_REGISTRO = Path(self.tmp.name) / "registro_itinerarios.txt"

    def tearDown(self):
        reg.RUTA_REGISTRO = self.original
        self.tmp.cleanup()

    def test_sin_numero_de_personas_no_reserva(self):
        datos = {k: v for k, v in self.DATOS.items() if k != "num_personas"}
        res = json.loads(reg.registrar_itinerario.invoke({"datos": datos}))
        self.assertFalse(res["registrado"])
        self.assertEqual(res["faltantes"], ["num_personas"])
        self.assertFalse(reg.RUTA_REGISTRO.exists())

    def test_reserva_completa_escribe_una_linea(self):
        res = json.loads(reg.registrar_itinerario.invoke({"datos": self.DATOS}))
        self.assertTrue(res["registrado"])
        self.assertEqual(res["codigo"], "RP-0001")
        self.assertEqual(len(reg.RUTA_REGISTRO.read_text(encoding="utf-8").splitlines()), 1)


class Mapa(unittest.TestCase):
    def test_genera_html_con_paradas(self):
        with tempfile.TemporaryDirectory() as d:
            destino = Path(d) / "mapa.html"
            res = generar_mapa_html([{"nombre": "Catedral", "lat": -0.2205, "lon": -78.5126,
                                      "llegada": "10:01", "salida": "10:31", "id": "ATR-091"}],
                                    FIXTURE["inicio"], ruta_salida=destino)
            self.assertTrue(res["ok"])
            self.assertIn("Catedral", destino.read_text(encoding="utf-8"))

    def test_sin_paradas_pide_datos(self):
        self.assertFalse(generar_mapa_html([])["ok"])


if __name__ == "__main__":
    unittest.main()