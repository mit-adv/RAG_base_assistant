import logging
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form

from backend.api.v1.deps import get_settings, get_vector_store
from app.core.config import Settings
from backend.domain.assistant import use_cases
from backend.domain.assistant.models import ChatMessage, ChatResponse
from backend.services.rag.vector_store import VectorStore

router = APIRouter(prefix="/assistant", tags=["assistant"])
logger = logging.getLogger(__name__)


@router.post("/chat", response_model=ChatResponse)
async def text_chat(
    chat_message: ChatMessage,
    settings: Settings = Depends(get_settings),
    vector_store: VectorStore = Depends(get_vector_store),
):
    """
    Text-based RAG assistant endpoint.
    """

    try:
        return await use_cases.text_chat(
            message=chat_message.message,
            top_k=chat_message.top_k,
            settings=settings,
            vector_store=vector_store,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("text_chat endpoint failed")
        raise HTTPException(status_code=500, detail="Internal server error") from exc



@router.post("/voice", response_model=ChatResponse)
async def voice_chat(
    audio: UploadFile = File(...),
    top_k: int | None = Form(None),
    settings: Settings = Depends(get_settings),
    vector_store: VectorStore = Depends(get_vector_store),
):
    """
    Minimal placeholder voice endpoint.

    Accepts an uploaded audio file and returns a JSON `ChatResponse`.
    This is a light-weight placeholder so the frontend can send audio while
    a full transcription + TTS pipeline is implemented.
    """

    try:
        # For now we don't process audio. In future: transcribe, run text_chat, synthesize TTS.
        return ChatResponse(answer="Voice endpoint received file: %s" % (audio.filename,))
    except Exception as exc:
        logger.exception("voice endpoint failed")
        raise HTTPException(status_code=500, detail="Internal server error") from exc

