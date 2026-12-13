"""Demostración exclusiva de RAG. Ejecutar con python -m pruebas.demo_rag."""

import argparse
import json
from tempfile import TemporaryDirectory

from langchain_core.embeddings import Embeddings

from agentes.agente_lugares import crear_agente_lugares, normal
from agentes.agente_normativa import Respuesta, crear_agente_normativa
from embeddings import vectorstore_lugares as lugares
from embeddings import vectorstore_normativa as normas

CASOS = [
    ("¿Puedo usar flash dentro de la iglesia?", "02", 4),
    ("¿Qué lugares debo evitar si uso silla de ruedas?", "02", 6),
    ("¿Qué ropa debo llevar a la iglesia?", "02", 3),
    ("¿Se permite entrar con mascotas?", "02", 7),
    ("¿Cuánto tarda la visita a una iglesia?", "01", 3),
    ("¿Cuánto cuesta la entrada de los museos grandes?", "01", 4),
    ("¿Cuánto cuesta subir a El Panecillo en taxi?", "01", 7),
    ("¿Qué datos son obligatorios para reservar un itinerario?", "01", 9),
]
GUSTOS = "historia colonial, arte religioso y comida típica"


class VectoresLocales(Embeddings):
    """Control léxico reproducible para pruebas sin API. No simula semántica."""

    def __init__(self):
        textos = [s["texto"] for p in normas.RUTA_BASE.glob("*.txt")
                  for s in normas.dividir_por_secciones(p)]
        textos.extend(f"{f['nombre']} {f['categoria']} {f['descripcion']}"
                      for f in lugares.leer_fichas())
        self.vocabulario = sorted(self._terminos(" ".join(textos)))

    @staticmethod
    def _terminos(texto):
        return {t for t in normal(texto).split() if len(t) > 3}

    def embed_query(self, text):
        terminos = self._terminos(text)
        return [float(t in terminos) for t in self.vocabulario]

    def embed_documents(self, texts):
        return [self.embed_query(t) for t in texts]


def comparar(db):
    """Acierto si el archivo y la sección esperados aparecen entre los k primeros."""
    aciertos = {1: 0, 3: 0}
    for pregunta, archivo, seccion in CASOS:
        docs = db.similarity_search(pregunta, k=max(aciertos))
        referencias = [(d.metadata["archivo"][:2], d.metadata["seccion"]) for d in docs]
        for k in aciertos:
            aciertos[k] += int((archivo, seccion) in referencias[:k])
        print(pregunta, referencias)
    for k, total in aciertos.items():
        print(f"top_k={k}  {total}/{len(CASOS)} aciertos")
    return aciertos


def mostrar(agente, **datos):
    respuesta = json.loads(agente.invoke(datos))
    print(json.dumps(respuesta, indent=2, ensure_ascii=False))


def demostrar_ambiguedad(db, agente):
    consulta = "San Francisco"
    primero = db.similarity_search(consulta, k=1)[0]
    print("Primera ficha sin desambiguar:", primero.metadata["nombre"])
    mostrar(agente, nombre=consulta)
    mostrar(agente, nombre="Mercado de San Francisco")


def verificar_api():
    """Prueba los dos modelos de RAG sin indexar los documentos."""
    from modelos import embeddings, llm

    vector = embeddings.embed_query("iglesia barroca")
    print(f"[OK] {embeddings.model} devolvió un vector de {len(vector)} dimensiones.")
    lector = llm.with_structured_output(Respuesta)
    resultado = lector.invoke("Devuelve una lista vacía en el campo fuentes.")
    if not isinstance(resultado, Respuesta) or resultado.fuentes:
        raise ValueError("El lector no devolvió la estructura esperada.")
    print(f"[OK] {llm.model} respondió con el formato de Normativa.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--local", action="store_true", help="Solo recuperación léxica sin API")
    modo.add_argument("--verificar-api", action="store_true",
                      help="Prueba los dos modelos de Gemini sin crear índices. Consume cuota.")
    args = parser.parse_args()
    if args.local:
        print("Control local con Chroma y presencia de palabras. Sin llamadas a Gemini.")
        modelo = VectoresLocales()
        with TemporaryDirectory() as carpeta:
            normativa = normas.crear_vectorstore(modelo, carpeta)
            fichas = lugares.crear_vectorstore(modelo, carpeta)
            try:
                comparar(normativa)
                demostrar_ambiguedad(fichas, crear_agente_lugares(fichas))
            finally:
                normativa._client.close()
                fichas._client.close()
        return

    try:
        import config
    except ValueError as error:
        parser.error(str(error))
    if config.GOOGLE_API_KEY.strip() in {"", "PEGA_AQUI_TU_API_KEY", "TU_API_KEY", "TU_CLAVE_AQUI"}:
        parser.error("Reemplaza la clave de ejemplo en el archivo .env.")
    if args.verificar_api:
        try:
            verificar_api()
        except Exception as error:
            # Los mensajes del proveedor pueden incluir datos de la solicitud.
            codigo = getattr(error, "code", None) or getattr(error.__cause__, "code", None)
            motivo = {
                400: "Revisa la clave y la configuración de los modelos.",
                401: "Revisa GOOGLE_API_KEY en .env.",
                403: "Revisa los permisos del proyecto en Google AI Studio.",
                429: "Revisa la cuota y los límites del proyecto en Google AI Studio.",
            }.get(codigo, "Revisa la conexión y el acceso a los modelos.")
            parser.exit(1, f"Error de Gemini ({codigo or type(error).__name__}). {motivo}\n")
        return
    print("Demo con Gemini. La primera ejecución indexa las dos bases y consume cuota.")
    normativa = normas.crear_vectorstore()
    lector = crear_agente_normativa(normativa)
    comparar(normativa)
    for pregunta in (CASOS[0][0], "¿Cuál es el mejor hotel del centro?", CASOS[1][0]):
        print(pregunta)
        mostrar(lector, pregunta=pregunta)

    fichas = lugares.crear_vectorstore()
    buscador = crear_agente_lugares(fichas)
    demostrar_ambiguedad(fichas, buscador)
    mostrar(buscador, nombre="Plaza de la Independencia")
    mostrar(buscador, nombre="Museo de los Dragones de Marte")
    mostrar(buscador, gustos=GUSTOS, excluir=["teatros"], limite=10)
    mostrar(buscador, nombre="Iglesia de la Compañía de Jesús", gustos=GUSTOS)


if __name__ == "__main__":
    main()
