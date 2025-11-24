# web_development

This folder contains the web development workspace for the Audio_Ass project: a Python backend, a Vite + React TypeScript frontend, a local knowledge base used for retrieval, and supporting utilities.
## Features

- 🎤 **Speech-to-Text**: Transcribes audio using OpenAI Whisper
- 🔍 **RAG Retrieval**: Finds relevant context from knowledge base using FAISS vector search
- 💬 **LLM Generation**: Generates answers using GPT-4o Realtime Preview with retrieved context
- 🔊 **Text-to-Speech**: Converts answers to audio using OpenAI TTS
- 📚 **Knowledge Base**: Automatically indexes documents from the `knowledge-base/` folder

## Features

- 🎤 **Speech-to-Text**: Transcribes audio using OpenAI Whisper
- 🔍 **RAG Retrieval**: Finds relevant context from knowledge base using FAISS vector search
- 💬 **LLM Generation**: Generates answers using GPT-4o Realtime Preview with retrieved context
- 🔊 **Text-to-Speech**: Converts answers to audio using OpenAI TTS
- 📚 **Knowledge Base**: Automatically indexes documents from the `knowledge-base/` folder

## Architecture

```
Audio Upload → Whisper Transcription → Vector Search (FAISS) → 
GPT-4o Realtime Preview with Context → TTS Synthesis → Audio Response
```

## Prerequisites

- Python 3.9+
- OpenAI API key
- Knowledge base documents in `knowledge-base/` folder

## Installation

1. **Clone the repository** (if applicable) or navigate to the project directory:
   ```bash
   cd web_development
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r app/requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the project root (optional, or set environment variable):
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```
   
   Or create `.env`:
   ```
   OPENAI_API_KEY=your-api-key-here
   ```

## Project Structure

```
web_development/
├── main.py                          # Application entry point
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── deps.py             # Shared FastAPI dependencies
│   │       └── routers/
│   │           └── assistant_router.py  # Assistant HTTP routes
│   ├── core/
│   │   ├── config.py               # Configuration settings
│   │   └── init_app.py             # App initialization
│   ├── domain/
│   │   └── assistant/
│   │       ├── models.py           # Pydantic/domain models
│   │       └── use_cases.py        # RAG use-case implementations
│   ├── services/
│   │   ├── external/
│   │   │   └── openai_client.py   # OpenAI API client
│   │   └── rag/
│   │       └── vector_store.py     # FAISS vector store
│   ├── utils/
│   │   └── doc_loader.py           # Document loading and chunking
│   └── requirements.txt
├── knowledge-base/                  # Your documents (markdown/text files)
│   ├── company/
│   ├── contracts/
│   ├── employees/
│   └── products/
└── data/                            # Auto-generated (FAISS index storage)
```

## Usage

1. **Start the server**:
   ```bash
   python main.py
   ```
   
   Or using uvicorn directly:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Access the API documentation**:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

3. **Test the endpoint**:
   
   Using curl:
   ```bash
   curl -X POST "http://localhost:8000/api/v1/assistant/voice" \
     -H "accept: audio/mpeg" \
     -H "Content-Type: multipart/form-data" \
     -F "audio=@your_audio_file.wav" \
     -F "top_k=4"
   ```
   
   Using Python requests:
   ```python
   import requests
   
   url = "http://localhost:8000/api/v1/assistant/voice"
   files = {"audio": open("your_audio_file.wav", "rb")}
   params = {"top_k": 4}
   
   response = requests.post(url, files=files, params=params)
   
   if response.headers.get("content-type") == "audio/mpeg":
       with open("response.mp3", "wb") as f:
           f.write(response.content)
       print("Audio response saved to response.mp3")
   else:
       print(response.json())
   ```

## API Endpoints

### POST `/api/v1/assistant/voice`

Processes an audio file and returns an audio response.

**Parameters:**
- `audio` (file): Audio file (mp3, wav, m4a, ogg, flac, webm)
- `top_k` (int, optional): Number of relevant documents to retrieve (default: 4)

**Response:**
- Success: Audio file (MP3) with the generated response
- Error: JSON with error details

## Configuration

Edit `app/core/config.py` or set environment variables to customize:

- `OPENAI_CHAT_MODEL`: LLM model (default: "gpt-4o-realtime-preview")
- `OPENAI_EMBEDDING_MODEL`: Embedding model (default: "text-embedding-3-large")
- `OPENAI_TTS_MODEL`: TTS model (default: "tts-1")
- `OPENAI_TTS_VOICE`: Voice for TTS (default: "alloy")
- `VECTOR_STORE_TOP_K`: Default number of retrieved documents (default: 4)
- `CHUNK_SIZE`: Text chunk size for documents (default: 1000)
- `CHUNK_OVERLAP`: Overlap between chunks (default: 200)
- `MAX_UPLOAD_SIZE`: Maximum upload size in bytes (default: 25MB)

## Knowledge Base

Place your documents (`.md` or `.txt` files) in the `knowledge-base/` folder. The system will:

1. Automatically load all documents on first request
2. Chunk them into smaller pieces
3. Create embeddings and store in FAISS
4. Use them for RAG retrieval

The vector store is persisted in the `data/` directory and will be reused across restarts.

## How It Works

1. **Upload**: User uploads an audio file
2. **Transcription**: Audio is transcribed to text using Whisper
3. **Vector Search**: The transcript is embedded and searched against the knowledge base
4. **Context Retrieval**: Top-K most relevant document chunks are retrieved
5. **Answer Generation**: GPT-4o Realtime Preview generates an answer using the retrieved context
6. **Audio Synthesis**: The answer is converted to speech using TTS
7. **Response**: Audio file is returned to the user

## Troubleshooting

### OpenAI API Key Error
- Ensure `OPENAI_API_KEY` is set in your environment
- Check that the API key is valid and has sufficient credits

### Vector Store Issues
- Delete the `data/` folder to rebuild the index
- Check that documents exist in `knowledge-base/`

### Audio Format Issues
- Supported formats: mp3, wav, m4a, ogg, flac, webm
- Maximum file size: 25MB (configurable)

## Development

### Running in Development Mode
```bash
uvicorn main:app --reload
```

### Code Structure
- `app/api/v1/assistant.py`: Main API endpoint
- `app/services/external/openai_client.py`: OpenAI API wrapper
- `app/services/repositories/vector_store.py`: FAISS vector store
- `app/utils/doc_loader.py`: Document loading utilities
- `app/core/config.py`: Configuration management

## License

This project is provided as-is for educational and development purposes.

## Support

For issues or questions, please check the API documentation at `/docs` or review the code comments.
