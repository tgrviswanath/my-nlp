# Project 27 - LLM Guardrails Safety Layer

Input/output safety layer: prompt injection detection, PII redaction, toxicity filtering, topic guardrails, and output validation.

## Architecture

```
Frontend :3000  →  Backend :8000  →  Guardrails Service :8001
  React/MUI        FastAPI/httpx      spaCy / transformers
                                      Prompt injection / PII
                                      Toxicity / topic guard
```

## Features
- Prompt injection detection
- PII detection and redaction (spaCy NER)
- Toxicity classification (transformers)
- Topic guardrails (blocklist + classifier)
- Output validation and sanitization

## Local Run

### Step 1 - Guardrails Service
```bash
cd guardrails-service && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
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

## Tests

```bash
# Real guardrail cases (injection blocked, PII redacted)
cd guardrails-service
pip install fastapi pydantic-settings pytest
pytest ../tests/guardrails-service -v

# Backend gateway
cd backend
pip install -r requirements.txt pytest httpx
pytest ../tests/backend -v
```
