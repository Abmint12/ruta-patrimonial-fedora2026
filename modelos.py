from google import genai
from langchain_google_genai import ChatGoogleGenerativeAI

from config import GOOGLE_API_KEY
from embeddings.gemini import GeminiEmbedding2

# Modelo de lenguaje
llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    temperature=0,
    google_api_key=GOOGLE_API_KEY
)

# Modelo de embeddings
embeddings = GeminiEmbedding2(genai.Client(api_key=GOOGLE_API_KEY))
