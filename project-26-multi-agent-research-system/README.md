# Project 26 - Multi-Agent Research System

LangGraph supervisor orchestrating specialized agents: Researcher, Writer, Fact-Checker, and Critic.

## Architecture

```
Frontend :3000  →  Backend :8000  →  Agent Service :8001  →  Ollama :11434
  React/MUI        FastAPI/httpx      LangGraph supervisor    llama3.2 (local)
                                      Researcher / Writer
                                      Fact-Checker / Critic
```

## Features
- Supervisor agent routing tasks to specialized sub-agents
- Researcher: web search + FAISS KB retrieval
- Writer: structured report generation
- Fact-Checker: claim verification
- Critic: quality scoring with feedback loop
- SSE streaming of intermediate steps

## Local Run

### Step 0 - Ollama
```bash
ollama pull llama3.2 && ollama serve
```

### Step 1 - Agent Service
```bash
cd agent-service && python -m venv venv && venv\Scripts\activate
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
