import os
import logging
from typing import List, Optional
from openai import OpenAI

logger = logging.getLogger(__name__)

# Lazy initialization of OpenAI client
_client = None


def get_client() -> OpenAI:
    """Get or create OpenAI client instance."""
    global _client
    if _client is None:
        # Try to get API key from environment or config
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            # Try loading from config (which loads from .env)
            try:
                from app.core.config import settings
                api_key = settings.OPENAI_API_KEY
            except Exception:
                pass
        
        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY environment variable is required. "
                "Set it in your environment or in a .env file."
            )
        
        _client = OpenAI(api_key=api_key)
    return _client


def embed_texts(texts: List[str], model: str = "text-embedding-3-large") -> List[List[float]]:
    """Create embeddings for a list of texts using OpenAI."""
    if not texts:
        return []
    try:
        resp = get_client().embeddings.create(model=model, input=texts)
        return [item.embedding for item in resp.data]
    except Exception as e:
        logger.error(f"Embedding creation failed: {e}")
        raise


def transcribe_audio(file_path: str, model: str = "whisper-1") -> str:
    """Transcribe audio file to text using OpenAI Whisper."""
    try:
        with open(file_path, "rb") as audio_file:
            transcript = get_client().audio.transcriptions.create(
                model=model,
                file=audio_file
            )
        return transcript.text
    except Exception as e:
        logger.error(f"Audio transcription failed: {e}")
        raise


def generate_text(
    prompt: str, 
    system: Optional[str] = None, 
    model: str = "gpt-4o", 
    max_tokens: int = 512,
    temperature: float = 0.7
) -> str:
    """Generate text response using the chat model."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    try:
        response = get_client().chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        if not response.choices or not response.choices[0].message.content:
            return ""
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Text generation failed: {e}")
        raise


def synthesize_audio(
    text: str, 
    out_path: str, 
    model: str = "tts-1", 
    voice: str = "alloy"
) -> str:
    """Synthesize text to audio using OpenAI TTS endpoint.
    
    Args:
        text: Text to convert to speech
        out_path: Path to save the audio file
        model: TTS model to use ('tts-1' or 'tts-1-hd')
        voice: Voice to use ('alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer')
    
    Returns:
        Path to the generated audio file
    """
    try:
        response = get_client().audio.speech.create(
            model=model,
            voice=voice,
            input=text
        )
        
        # Write the audio content to file
        response.stream_to_file(out_path)
        return out_path
    except Exception as e:
        logger.error(f"Audio synthesis failed: {e}")
        raise
