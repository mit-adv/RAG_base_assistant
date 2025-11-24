from app.core.config import settings
from backend.services.rag.vector_store import VectorStore


def get_settings():
    """Return application settings (FastAPI dependency)."""

    return settings


def get_vector_store():
    """Return a vector store instance (FastAPI dependency)."""

    return VectorStore(embedding_dim=settings.EMBEDDING_DIM)

