# Project 25 - LLM Evaluation Pipeline

Automated LLM evaluation: RAGAS metrics, LLM-as-judge, hallucination detection, and regression tracking.

## Architecture

```
Frontend :3000  →  Backend :8000  →  Eval Service :8001  →  Ollama :11434
  React/MUI        FastAPI/httpx      RAGAS / BERTScore      llama3.2 (local)
                                      LLM judge
```

## Features
- RAGAS evaluation (faithfulness, answer relevancy, context recall)
- LLM-as-judge scoring
- Hallucination detection
- Regression tracking across model versions

## Local Run

### Step 0 - Ollama
```bash
ollama pull llama3.2 && ollama serve
```

### Step 1 - Eval Service
```bash
cd eval-service && python -m venv venv && venv\Scripts\activate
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
