from typing import List, Optional

from pydantic import BaseModel


class ChatMessage(BaseModel):
    """
    Chat message model.

    Args:
        message: The user's question or message
        top_k: Number of relevant document chunks to retrieve from the knowledge base (default: settings value)
               - Higher values (e.g., 8-10) = more context but potentially more noise
               - Lower values (e.g., 2-3) = focused context but may miss information
               - Must be > 0
    """

    message: str
    top_k: Optional[int] = None


class ChatResponse(BaseModel):
    """Structured response returned by the assistant."""

    answer: str
    sources: Optional[List[str]] = None

