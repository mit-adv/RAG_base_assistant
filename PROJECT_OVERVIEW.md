# Project Overview — web_development (Audio_Ass)

## 🚧 Repository Layout (quick)

- `backend/` — FastAPI backend (API routes, core config, services)
- `frontend/` — Vite + React + TypeScript frontend app
- `knowledge-base/` — Markdown documents used for RAG retrieval
- `data/` — Persisted vector store and generated artifacts

## 🎯 Main Files to Review

### 1. **`main.py`** - Application Entry Point
- FastAPI application setup
- CORS configuration
- Server initialization
- **Start here** to understand the application structure

### 2. **`app/api/v1/assistant.py`** - Core RAG Implementation ⭐
- **Main endpoint**: `POST /api/v1/assistant/chat`
- RAG pipeline: Vector search → Context retrieval → LLM generation
- This is the **heart of the project** - shows the complete RAG workflow

### 3. **`app/services/repositories/vector_store.py`** - Vector Store
- FAISS-based vector database
- Document embedding and similarity search
- Persistent storage implementation

### 4. **`app/services/external/openai_client.py`** - OpenAI Integration
- Embeddings (text-embedding-3-large)
- Chat completions (gpt-4o)
- Clean API wrapper

### 5. **`app/core/config.py`** - Configuration
- All settings in one place
- Environment variable management
- Model configurations

## 📊 Architecture Flow

```
User Text Input
    ↓
POST /api/v1/assistant/chat
    ↓
Vector Store Search (FAISS)
    ↓
Retrieve top_k relevant chunks
    ↓
Build RAG prompt with context
    ↓
GPT-4o generates answer
    ↓
Return JSON response
```

## 🔑 Key Features

1. **RAG (Retrieval-Augmented Generation)**
   - Searches knowledge base for relevant context
   - Uses retrieved context to generate accurate answers

2. **Vector Search**
   - FAISS for fast similarity search
   - OpenAI embeddings for semantic understanding

3. **Knowledge Base Integration**
   - Automatically indexes documents from `knowledge-base/` folder
   - Supports markdown and text files

4. **Configurable Parameters**
   - `top_k`: Number of document chunks to retrieve
   - Model selection via config
   - Chunk size and overlap settings

## 📁 Project Structure

```
web_development/
├── main.py                          # ⭐ Entry point
├── app/
│   ├── api/v1/
│   │   └── assistant.py            # ⭐ Main RAG endpoint
│   ├── core/
│   │   ├── config.py               # Configuration
│   │   └── init_app.py             # App initialization
│   ├── services/
│   │   ├── external/
│   │   │   └── openai_client.py   # OpenAI API wrapper
│   │   └── repositories/
│   │       └── vector_store.py     # Vector database
│   └── utils/
│       └── doc_loader.py           # Document loading
└── knowledge-base/                  # Source documents
```

## 🚀 Quick Demo

**Endpoint**: `POST /api/v1/assistant/chat`

**Request**:
```json
{
  "message": "Who is Alex Chen?",
  "top_k": 4
}
```

**Response**:
```json
{
  "answer": "Alex Chen is a Senior Backend Software Engineer...",
  "sources": ["knowledge-base/employees/Alex Chen.md"]
}
```

## 💡 What Makes This Project Stand Out

1. **Clean Architecture**: Separation of concerns (API, services, repositories)
2. **Production-Ready**: Error handling, logging, validation
3. **Scalable**: Vector store persists between requests
4. **Configurable**: Easy to adjust models and parameters
5. **Well-Documented**: Clear code comments and docstrings

## 📝 For Team Lead Review

**Start with**: `app/api/v1/assistant.py` - This shows the complete RAG implementation in one file (~178 lines)

**Then review**: 
- `main.py` for application setup
- `app/services/repositories/vector_store.py` for data layer
- `app/core/config.py` for configuration management

**API Documentation**: Available at `http://localhost:8000/docs` when server is running

