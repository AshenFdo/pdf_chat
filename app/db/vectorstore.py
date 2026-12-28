from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.core.config import settings


def make_vectorstore(embeddings: Embeddings, directory:str) -> Chroma:
    """Create Chroma Vectorstore with Google Gemini Embeddings."""
    return Chroma(
        collection_name="pdf_chunks",
        embedding_function=embeddings,
        persist_directory=directory
    )


@lru_cache
def get_vector_store()-> Chroma:
    """Get Chroma Vectorstore with Google Gemini Embeddings."""
    embeddings = GoogleGenerativeAIEmbeddings(
        model = settings.embedding_model,
        google_api_key = settings.google_api_key.get_secret_value()
    )
    return make_vectorstore(embeddings,directory=settings.chroma_dir)