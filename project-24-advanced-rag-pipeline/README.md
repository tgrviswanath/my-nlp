# Project 24 - Advanced RAG Pipeline

Hybrid search RAG with HyDE, multi-query expansion, cross-encoder reranking, and agentic RAG fallback.

**Production-oriented upgrades in this project:**
- Disk-persisted FAISS + BM25 index (`rag-service/indexes/`)
- API key auth on the backend (`X-API-Key`)
- Streaming answers over SSE (`POST /api/v1/rag/query/stream`)

## Architecture

```
Frontend :3000  →  Backend :8000  →  RAG Service :8001  →  Ollama :11434
  React/MUI        FastAPI/httpx      LangChain RAG          llama3.2 (local)
  X-API-Key          API_KEY gate       BM25 + FAISS hybrid
  SSE stream                            HyDE / multi-query
                                        indexes/ on disk
```

## Features
- Hybrid BM25 + FAISS retrieval (RRF fusion)
- HyDE (Hypothetical Document Embeddings)
- Multi-query expansion
- Cross-encoder reranking
- Agentic RAG with self-correction
- Persistent index (survives restart)
- Backend API key (`X-API-Key`)
- Streaming answers (SSE)

## Auth

Default local key: `dev-rag-key`

| Service  | Env var              | Header      |
|----------|----------------------|-------------|
| Backend  | `API_KEY`            | checks it   |
| Frontend | `REACT_APP_API_KEY`  | sends it    |

Set `API_KEY=` (empty) on the backend to disable auth for local demos.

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
| POST | `/api/v1/rag/ingest` | Index text; persisted to disk |
| POST | `/api/v1/rag/query` | Non-streaming RAG |
| POST | `/api/v1/rag/query/stream` | SSE: `meta` → `token*` → `done` |
| POST | `/api/v1/rag/compare` | Side-by-side strategies |
| GET | `/api/v1/rag/stats` | Chunk/doc counts + `persisted` |

All `/api/v1/*` routes require `X-API-Key` when `API_KEY` is set. `/health` stays open.

## Docker
```bash
docker-compose up --build
```

Index data is stored in the `rag-indexes` volume.

## Tests
```bash
cd backend
pip install -r requirements.txt pytest httpx
pytest ../tests/backend -v
```
