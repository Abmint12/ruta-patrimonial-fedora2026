"""Pruebas de las dos herramientas RAG con Chroma real y sin credenciales."""

import json
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import httpx
from google import genai
from google.genai import types

from agentes.agente_lugares import crear_agente_lugares
from agentes.agente_normativa import Respuesta, crear_agente_normativa
from embeddings import vectorstore_lugares as lugares
from embeddings import vectorstore_normativa as normas
from embeddings.comun import RAIZ
from embeddings.gemini import GeminiEmbedding2
from pruebas.demo_rag import CASOS, VectoresLocales
from tools.reglas_guia import UMBRAL_INTERES


class PruebasGeminiEmbedding2(unittest.TestCase):
    """Inspecciona la petición que serializa el SDK sin conectarse a Google."""

    def setUp(self):
        self.peticiones = []

        def responder(request):
            lote = json.loads(request.content)["requests"]
            self.peticiones.append(lote)
            datos = [{"values": [float(i), 1.0]} for i in range(len(lote))]
            return httpx.Response(200, json={"embeddings": datos})

        opciones = types.HttpOptions(client_args={"transport": httpx.MockTransport(responder)})
        cliente = genai.Client(api_key="clave-ficticia", http_options=opciones)
        self.addCleanup(cliente.close)
        self.modelo = GeminiEmbedding2(cliente)

    def test_tarea_en_texto_y_un_vector_por_documento(self):
        self.assertEqual(self.modelo.embed_documents([]), [])
        self.assertEqual(self.modelo.embed_documents(["Museo", "Plaza"]), [[0, 1], [1, 1]])
        self.assertEqual(self.modelo.embed_query("arte"), [0, 1])
        documentos, consulta = self.peticiones
        for dato in documentos + consulta:
            self.assertNotIn("taskType", dato)
            self.assertEqual(dato["model"], "models/gemini-embedding-2")
        self.assertEqual([d["content"]["parts"] for d in documentos],
                         [[{"text": "title: none | text: Museo"}],
                          [{"text": "title: none | text: Plaza"}]])
        self.assertEqual(consulta[0]["content"]["parts"],
                         [{"text": "task: search result | query: arte"}])

    def test_rechaza_lotes_incompletos_o_vacios(self):
        for respuesta in ([], [{"values": [1.0]}], [{"values": [1.0]}, {"values": []}]):
            with self.subTest(respuesta=respuesta), patch.object(
                self.modelo.client.models, "embed_content",
                return_value=types.EmbedContentResponse(embeddings=respuesta)
            ):
                with self.assertRaisesRegex(ValueError, "vector no vacío"):
                    self.modelo.embed_documents(["Museo", "Plaza"])

    def test_reindexa_solo_si_cambia_el_formato(self):
        with TemporaryDirectory() as carpeta:
            for prefijo, total in [("", 18), ("title: none | text: ", 36),
                                   ("title: none | text: ", 36)]:
                self.modelo.prefijo_documento = prefijo
                db = normas.crear_vectorstore(self.modelo, carpeta)
                db._client.close()
                self.assertEqual(sum(map(len, self.peticiones)), total)


class PruebasRAG(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.carpeta = TemporaryDirectory()
        cls.addClassCleanup(cls.carpeta.cleanup)
        cls.modelo = VectoresLocales()
        cls.normativa = normas.crear_vectorstore(cls.modelo, cls.carpeta.name)
        cls.addClassCleanup(cls.normativa._client.close)
        cls.lugares = lugares.crear_vectorstore(cls.modelo, cls.carpeta.name)
        cls.addClassCleanup(cls.lugares._client.close)
        cls.buscador = crear_agente_lugares(cls.lugares)
        cls.fichas = {f["id"]: f for f in lugares.leer_fichas()}

    def buscar(self, **consulta):
        return json.loads(self.buscador.invoke(consulta))

    def test_secciones_independientes(self):
        indice = self.normativa.get()
        self.assertEqual(len(indice["ids"]), 18)
        self.assertEqual({(m["archivo"][:2], m["seccion"]) for m in indice["metadatas"]},
                         {(f, n) for f in ("01", "02") for n in range(1, 10)})
        for doc, m in zip(indice["documents"], indice["metadatas"], strict=True):
            self.assertTrue(doc.startswith(f"{m['seccion']}. {m['titulo']}\n"))
            self.assertNotIn("LATITUD", doc)

    def test_una_ficha_por_lugar_sin_coordenadas_en_el_texto(self):
        indice = self.lugares.get()
        self.assertEqual(len(indice["ids"]), 117)
        centro = 0
        for texto, m in zip(indice["documents"], indice["metadatas"], strict=True):
            ficha = self.fichas[m["id"]]
            self.assertEqual(texto, "\n".join(ficha[k] for k in ("nombre", "categoria", "descripcion")))
            for campo in ("lat", "lon"):
                self.assertIsInstance(m[campo], float)
                self.assertEqual(m[campo], ficha[campo])
                self.assertNotIn(str(m[campo]), texto)
            if m["parroquia"] == lugares.CENTRO:
                centro += 1
                self.assertEqual(json.loads(m["vector_descripcion"]),
                                 self.modelo.embed_query(ficha["descripcion"]))
        self.assertEqual(centro, 42)

    def test_reabrir_no_consume_embeddings(self):
        with patch.object(self.modelo, "embed_documents", side_effect=AssertionError):
            for modulo in (normas, lugares):
                db = modulo.crear_vectorstore(self.modelo, self.carpeta.name)
                db._client.close()

    def test_cita_verificable_de_flash_y_accesibilidad(self):
        for pregunta, frase, seccion in [(CASOS[0][0], "prohibido usar flash", 4),
                                         (CASOS[1][0], "evitar La Ronda", 6)]:
            with self.subTest(pregunta=pregunta):
                def seleccionar(mensajes):
                    datos = json.loads(mensajes[1][1])
                    return Respuesta(fuentes=[int(i) for i, linea in datos["enunciados"].items()
                                               if frase in linea["texto"]])

                lector = Mock(invoke=seleccionar)
                agente = crear_agente_normativa(self.normativa, lector)
                texto = json.loads(agente.invoke({"pregunta": pregunta}))["texto"]
                self.assertIn(frase, texto)
                self.assertIn(f"[02_Recomendaciones_al_Visitante.txt, sección {seccion}]", texto)

    def test_sin_evidencia_o_referencia_invalida(self):
        lector = Mock()
        agente = crear_agente_normativa(self.normativa, lector)
        for fuentes in ([], [0], [1, 999]):
            lector.invoke.return_value = Respuesta(fuentes=fuentes)
            res = json.loads(agente.invoke({"pregunta": "¿Cuál es el mejor hotel del centro?"}))
            self.assertEqual(res, {"ok": True, "texto": "No tengo esa información"})

    def test_plaza_y_nombre_alternativo(self):
        for nombre in ("Plaza Grande", "Plaza de la Independencia"):
            res = self.buscar(nombre=nombre)
            self.assertEqual(res["inicio"], {"nombre": "Plaza Grande", "lat": -0.219922, "lon": -78.512084})
            self.assertNotIn("vector_descripcion", res["lugar"])
        self.assertEqual(self.buscar(nombre="Yaku Parque Museo del Agua")["lugar"]["id"], "ATR-031")
        self.assertEqual(self.buscar(nombre="cerca del Mercado Central")["lugar"]["id"], "ATR-130")

    def test_ambiguedad_y_seleccion_por_id(self):
        res = self.buscar(nombre="San Francisco")
        self.assertFalse(res["ok"])
        self.assertNotIn("inicio", res)
        self.assertEqual({op["id"] for op in res["opciones"]}, {"ATR-094", "ATR-131", "ATR-023"})
        tulipe = self.buscar(nombre="Complejo Arqueológico Tulipe")
        self.assertEqual({op["parroquia"] for op in tulipe["opciones"]}, {"Gualea", "Nanegalito"})
        self.assertEqual(self.buscar(nombre="ATR-058")["lugar"]["parroquia"], "Gualea")

    def test_fuera_del_catalogo_y_campos_faltantes(self):
        for nombre in ("Museo de los Dragones de Marte", "Plaza de San Francisco"):
            self.assertEqual(self.buscar(nombre=nombre)["mensaje"], "No tengo esa información")
        self.assertFalse(self.buscar()["ok"])
        self.assertEqual(self.buscar(gustos="arte", limite=0)["faltantes"], ["limite"])
        norma = crear_agente_normativa(self.normativa, Mock())
        self.assertEqual(json.loads(norma.invoke({}))["faltantes"], ["pregunta"])

    def test_placa_y_contrato_de_candidato(self):
        ruta = RAIZ / "pruebas/fixtures/lugar_placa_ejemplo.json"
        placa = json.loads(ruta.read_text(encoding="utf-8"))
        consulta = self.fichas["ATR-085"]["descripcion"]
        res = self.buscar(nombre=placa["lugar_identificado"], gustos=consulta)
        for campo, valor in placa["ficha_esperada"].items():
            self.assertEqual(res["lugar"][campo], valor)
        candidato, = res["candidatos"]
        self.assertAlmostEqual(candidato.pop("interes"), 1.0)
        self.assertEqual(candidato, {
            **placa["ficha_esperada"], "tipo": "iglesia",
            "duracion_min": 30, "costo_entrada_usd": 5.0,
        })

    def test_interes_umbral_y_filtros(self):
        gustos = self.fichas["ATR-051"]["descripcion"]
        res = self.buscar(gustos=gustos)
        self.assertEqual(res["candidatos"][0]["id"], "ATR-051")
        self.assertTrue(all(c["interes"] >= UMBRAL_INTERES for c in res["candidatos"]))
        self.assertEqual(self.buscar(nombre="Basílica", gustos=gustos,
                                     movilidad_reducida=True)["candidatos"], [])
        self.assertEqual(self.buscar(nombre="Basílica", gustos=gustos, excluir=["basílicas"])["candidatos"], [])
        self.assertEqual(self.buscar(nombre="Plaza Grande", gustos="flash")["candidatos"], [])

    def test_contrato_de_los_candidatos_del_equipo(self):
        archivo = RAIZ / "pruebas/fixtures/candidatos_ejemplo.json"
        ejemplo = json.loads(archivo.read_text(encoding="utf-8"))
        for esperado in ejemplo["candidatos"]:
            codigo = esperado["id"]
            if esperado["tipo"] == "otro":
                continue
            with self.subTest(codigo=codigo):
                respuesta = self.buscar(nombre=codigo, gustos=self.fichas[codigo]["descripcion"],
                                        catedral_en_culto=True)
                candidato, = respuesta["candidatos"]
                for campo in ("nombre", "tipo", "lat", "lon", "duracion_min", "horario", "costo_entrada_usd"):
                    self.assertEqual(candidato[campo], esperado[campo])

    def test_orden_limite_y_umbral_inclusivo(self):
        # Vectores unitarios controlados para comprobar el borde exacto de 0,35.
        datos = []
        for codigo, coseno in [("ATR-085", 0.35), ("ATR-094", 0.349), ("ATR-091", 0.8)]:
            vector = [coseno, (1 - coseno ** 2) ** 0.5]
            datos.append({**self.fichas[codigo], "vector_descripcion": json.dumps(vector)})
        db = Mock()
        db.get.return_value = {"metadatas": datos}
        db.embeddings.embed_query.return_value = [1, 0]
        agente = crear_agente_lugares(db)
        for limite, ids in [(1, ["ATR-091"]), (5, ["ATR-091", "ATR-085"])]:
            respuesta = json.loads(agente.invoke({"gustos": "arte", "limite": limite}))
            self.assertEqual([c["id"] for c in respuesta["candidatos"]], ids)

    def test_sin_inventar_tiempos_ni_precios(self):
        gustos = self.fichas["ATR-037"]["descripcion"]
        respuesta = self.buscar(gustos=gustos)
        self.assertEqual(respuesta["sin_duracion"][0]["id"], "ATR-037")
        self.assertNotIn("costo_entrada_usd", respuesta["sin_duracion"][0])
        filtrada = self.buscar(gustos=gustos, excluir=["teatros"])
        self.assertNotIn("ATR-037", str(filtrada))
        catedral = self.fichas["ATR-091"]
        res = self.buscar(nombre=catedral["nombre"], gustos=catedral["descripcion"], catedral_en_culto=True)
        self.assertEqual(res["candidatos"][0]["costo_entrada_usd"], 0.0)
