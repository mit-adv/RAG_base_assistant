import logging
import os
from typing import List, Optional

from backend.domain.assistant.models import ChatResponse
from app.services.external import openai_client
from backend.services.rag.vector_store import VectorStore
from backend.utils.doc_loader import load_text_files, chunk_text

logger = logging.getLogger(__name__)


def ensure_vector_store_populated(vs: VectorStore, settings) -> None:
    """Populate the vector store with knowledge base documents if it is empty."""

    kb_dir = settings.KNOWLEDGE_BASE_DIR
    if vs.index.ntotal > 0:
        return

    logger.info("Vector store is empty. Loading documents from %s", kb_dir)

    if not os.path.exists(kb_dir):
        logger.warning("Knowledge base directory not found: %s", kb_dir)
        return

    docs = load_text_files(kb_dir)
    if not docs:
        logger.warning("No documents found in knowledge base")
        return

    chunk_size = settings.CHUNK_SIZE
    chunk_overlap = settings.CHUNK_OVERLAP

    to_add: List[dict] = []
    for doc in docs:
        text = doc["text"]
        if not text or not text.strip():
            continue
        for idx, chunk in enumerate(chunk_text(text, chunk_size=chunk_size, overlap=chunk_overlap)):
            cleaned_chunk = chunk.strip()
            if cleaned_chunk:
                to_add.append(
                    {
                        "id": f"{doc['id']}_chunk_{idx}",
                        "text": cleaned_chunk,
                        "meta": {"source": doc["id"]},
                    }
                )

    if to_add:
        logger.info("Adding %s chunks to vector store", len(to_add))
        vs.add_documents(to_add)
        logger.info("Vector store populated successfully")


async def text_chat(
    *,
    message: str,
    top_k: Optional[int],
    settings,
    vector_store: VectorStore,
) -> ChatResponse:
    """RAG-based text chat use-case."""

    user_message = (message or "").strip()
    if not user_message:
        raise ValueError("Message cannot be empty")

    resolved_top_k = top_k if top_k is not None else settings.VECTOR_STORE_TOP_K
    if resolved_top_k <= 0:
        raise ValueError("top_k must be greater than 0. It represents the number of document chunks to retrieve.")

    # Ensure the vector store is ready
    ensure_vector_store_populated(vector_store, settings)

    logger.info("Searching for relevant context (top_k=%s)...", resolved_top_k)
    results = vector_store.search(user_message, k=resolved_top_k)
    contexts = [r.get("text", "") for r in results if r.get("text")]
    sources = [r.get("meta", {}).get("source", "") for r in results if r.get("text")]

    if not contexts:
        logger.warning("No relevant context found in knowledge base")
        contexts = ["No relevant information found in the knowledge base."]
        sources = []

    context_text = "\n---\n".join(contexts)
    system_prompt = (
        "You are a helpful assistant that answers questions based on the provided context. "
        "If the answer is not in the context, respond concisely and say you don't know. "
        "Keep your responses clear and conversational."
    )
    user_prompt = (
        f"Context from knowledge base:\n{context_text}\n\n"
        f"User question: {user_message}\n\n"
        f"Please provide a helpful answer based on the context above."
    )

    logger.info("Generating answer...")
    answer_text = openai_client.generate_text(
        prompt=user_prompt,
        system=system_prompt,
        model=settings.OPENAI_CHAT_MODEL,
        max_tokens=512,
        temperature=0.7,
    )

    if not answer_text or not answer_text.strip():
        raise RuntimeError("Failed to generate answer")

    logger.info("Generated answer: %s...", answer_text[:100])

    unique_sources = sorted({src for src in sources if src})
    return ChatResponse(answer=answer_text.strip(), sources=unique_sources or None)

