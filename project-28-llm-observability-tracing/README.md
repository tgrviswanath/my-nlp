# Project 28 - LLM Observability & Tracing

Full observability stack: Langfuse tracing, token cost tracking, RAG pipeline, and performance dashboards.

## Architecture

```
Frontend :3000  →  Backend :8000  →  LLM Service :8001  →  Ollama :11434
  React/MUI        FastAPI/httpx      LangChain + Langfuse    llama3.2 (local)
                                      Cost tracker
Langfuse UI :3001 (separate container)
```

## Features
- Langfuse trace integration (spans, generations, scores)
- Token usage and cost tracking
- RAG pipeline with traced steps
- Performance dashboard (latency, cost, quality trends)

## Langfuse Setup (Docker)
Add to docker-compose or run separately:
```yaml
# Add to docker-compose.yml for Langfuse
# See: https://langfuse.com/docs/deployment/local
```
Or run: `docker run -p 3001:3000 langfuse/langfuse`

## Local Run

### Step 1 - LLM Service
```bash
cd llm-service && python -m venv venv && venv\Scripts\activate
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
