import json
import logging
import os
from typing import Dict, List

import faiss
import numpy as np

from app.core.config import settings
from app.services.external import openai_client

logger = logging.getLogger(__name__)

DATA_DIR = settings.DATA_DIR
INDEX_PATH = os.path.join(DATA_DIR, "faiss.index")
META_PATH = os.path.join(DATA_DIR, "metadata.json")


class VectorStore:
    """Simple FAISS-based vector store with metadata persistence."""

    def __init__(self, index_path: str = None, meta_path: str = None, embedding_dim: int = None):
        self.index_path = index_path or INDEX_PATH
        self.meta_path = meta_path or META_PATH
        self.embedding_dim = embedding_dim or settings.EMBEDDING_DIM

        os.makedirs(DATA_DIR, exist_ok=True)

        if os.path.exists(self.index_path) and os.path.exists(self.meta_path):
            self._load()
        else:
            self.index = faiss.IndexFlatL2(self.embedding_dim)
            self.metadata: List[Dict] = []

    def _load(self) -> None:
        self.index = faiss.read_index(self.index_path)
        with open(self.meta_path, "r", encoding="utf-8") as fh:
            self.metadata = json.load(fh)

    def _save(self) -> None:
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, "w", encoding="utf-8") as fh:
            json.dump(self.metadata, fh, ensure_ascii=False)

    def add_documents(self, docs: List[Dict[str, str]]) -> None:
        """Add documents to the vector store."""
        if not docs:
            return

        texts = [d["text"] for d in docs]
        logger.info("Creating embeddings for %s documents...", len(texts))
        embeds = openai_client.embed_texts(texts, model=settings.OPENAI_EMBEDDING_MODEL)
        arr = np.array(embeds, dtype="float32")

        if self.index.ntotal == 0:
            # If empty, create an index with correct dimension
            self.index = faiss.IndexFlatL2(arr.shape[1])
            self.embedding_dim = arr.shape[1]

        self.index.add(arr)
        for doc in docs:
            self.metadata.append(
                {
                    "id": doc.get("id"),
                    "meta": doc.get("meta", {}),
                    "text": doc.get("text"),
                }
            )

        self._save()
        logger.info("Added %s documents to vector store. Total: %s", len(docs), self.index.ntotal)

    def search(self, query: str, k: int = 4) -> List[Dict]:
        emb = openai_client.embed_texts([query])[0]
        xq = np.array([emb], dtype="float32")
        if self.index.ntotal == 0:
            return []
        _, indexes = self.index.search(xq, k)
        results = []
        for idx in indexes[0]:
            if idx < len(self.metadata):
                results.append(self.metadata[idx])
        return results

    def clear(self) -> None:
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        self.metadata = []
        self._save()

