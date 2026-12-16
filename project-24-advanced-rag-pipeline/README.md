# Project 24 - Advanced RAG Pipeline

Hybrid search RAG with HyDE, multi-query expansion, cross-encoder reranking, and agentic RAG fallback.

**Production-oriented upgrades:**
- **Chroma** persistent vector DB (default) + BM25 hybrid / RRF
- API key auth on the backend (`X-API-Key`)
- Streaming answers over SSE (`POST /api/v1/rag/query/stream`)

## Architecture

```
Frontend :3000  →  Backend :8000  →  RAG Service :8001  →  Ollama :11434
  React/MUI        FastAPI/httpx      Hybrid RAG            llama3.2 (local)
  X-API-Key          API_KEY gate       Chroma + BM25
  SSE stream                            HyDE / multi-query
                                        indexes/chroma/
```

## Features
- Hybrid BM25 + **Chroma** dense retrieval (RRF fusion)
- Optional `VECTOR_BACKEND=faiss` legacy path
- HyDE, multi-query, cross-encoder reranking, agentic RAG
- Persistent Chroma collection (survives restart)
- Backend API key + SSE streaming

## Vector backend

| Env | Value | Notes |
|-----|--------|------|
| `VECTOR_BACKEND` | `chroma` (default) | PersistentClient under `indexes/chroma/` |
| `VECTOR_BACKEND` | `faiss` | Legacy FAISS files under `indexes/` |
| `CHROMA_COLLECTION` | `rag_chunks` | Collection name |

## Auth

Default local key: `dev-rag-key`

| Service  | Env var              | Header      |
|----------|----------------------|-------------|
| Backend  | `API_KEY`            | checks it   |
| Frontend | `REACT_APP_API_KEY`  | sends it    |

## Local Run

### Step 0 - Ollama
```bash
ollama pull llama3.2 && ollama serve
```

### Step 1 - RAG Service
```bash
cd rag-service && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### Step 2 - Backend
```bash
cd backend && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Step 3 - Frontend
```bash
cd frontend
copy .env.example .env
npm install && npm start
```

## Key APIs

| Method | Path | Notes |
|--------|------|-------|
| POST | `/api/v1/rag/ingest` | Index text into Chroma + BM25 |
| POST | `/api/v1/rag/query` | Non-streaming RAG |
| POST | `/api/v1/rag/query/stream` | SSE: `meta` → `token*` → `done` |
| POST | `/api/v1/rag/compare` | Side-by-side strategies |
| GET | `/api/v1/rag/stats` | Includes `vector_backend`, `chroma_path` |

## Docker
```bash
docker-compose up --build
```

Chroma + BM25 data live in the `rag-indexes` volume (`VECTOR_BACKEND=chroma`).

## Tests
```bash
cd rag-service
pip install -r requirements.txt pytest
pytest ../tests/rag-service -v

cd backend
pip install -r requirements.txt pytest httpx
pytest ../tests/backend -v
```
