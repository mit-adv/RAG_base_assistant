import os
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


def load_text_files(root: str, exts: List[str] = (".md", ".txt")) -> List[Dict[str, str]]:
    """Recursively load text files from a folder.
    
    Args:
        root: Root directory to search for text files
        exts: List of file extensions to include
    
    Returns:
        List of dicts with keys 'id', 'text', and 'meta'
    """
    docs = []
    if not os.path.exists(root):
        logger.warning(f"Directory does not exist: {root}")
        return docs
    
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            if any(fn.lower().endswith(e) for e in exts):
                path = os.path.join(dirpath, fn)
                try:
                    with open(path, "r", encoding="utf-8") as fh:
                        text = fh.read().strip()
                    if text:  # Only add non-empty files
                        docs.append({
                            "id": path,
                            "text": text,
                            "meta": {"path": path, "filename": fn}
                        })
                except Exception as e:
                    logger.warning(f"Failed to load {path}: {e}")
                    continue
    
    logger.info(f"Loaded {len(docs)} documents from {root}")
    return docs


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200):
    """Yield chunks of text with overlap.
    
    Args:
        text: Text to chunk
        chunk_size: Size of each chunk in characters
        overlap: Number of characters to overlap between chunks
    
    Yields:
        Text chunks
    """
    if chunk_size <= 0:
        yield text
        return
    
    if not text or not text.strip():
        return
    
    start = 0
    length = len(text)
    
    while start < length:
        end = min(start + chunk_size, length)
        chunk = text[start:end].strip()
        if chunk:
            yield chunk
        start = end - overlap if end - overlap > start else end
