"""Búsqueda con Gemini Embedding 2 mediante la interfaz de LangChain."""

from google import genai
from google.genai import types
from langchain_core.embeddings import Embeddings


class GeminiEmbedding2(Embeddings):
    model = "gemini-embedding-2"
    # El formato de los documentos forma parte de la firma del índice de Chroma.
    prefijo_documento = "title: none | text: "

    def __init__(self, client: genai.Client):
        self.client = client

    def _vectores(self, textos: list[str]) -> list[list[float]]:
        if not textos:
            return []
        # Un Content por texto evita que Gemini combine todo el lote en un vector.
        contenidos = [types.Content(parts=[types.Part(text=t)]) for t in textos]
        resultado = self.client.models.embed_content(model=self.model, contents=contenidos)
        vectores = [e.values for e in resultado.embeddings or []]
        if len(vectores) != len(textos) or not all(vectores):
            raise ValueError("Gemini debe devolver un vector no vacío por cada texto.")
        return vectores

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._vectores([self.prefijo_documento + texto for texto in texts])

    def embed_query(self, text: str) -> list[float]:
        # Embedding 2 recibe la tarea en el texto de la consulta.
        return self._vectores([f"task: search result | query: {text}"])[0]
