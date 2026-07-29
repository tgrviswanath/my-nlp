# Project 24 - Advanced RAG Pipeline

Hybrid search RAG with HyDE, multi-query expansion, cross-encoder reranking, and agentic RAG fallback.

## Architecture

```
Frontend :3000  →  Backend :8000  →  RAG Service :8001  →  Ollama :11434
  React/MUI        FastAPI/httpx      LangChain RAG          llama3.2 (local)
                                      BM25 + FAISS hybrid
                                      HyDE / multi-query
```

## Features
- Hybrid BM25 + FAISS retrieval
- HyDE (Hypothetical Document Embeddings)
- Multi-query expansion
- Cross-encoder reranking
- Agentic RAG with self-correction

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
uvicorn app.main:app --reload --port 8000
```

### Step 3 - Frontend
```bash
cd frontend && npm install && npm start
```

## Docker
```bash
docker-compose up --build
```
