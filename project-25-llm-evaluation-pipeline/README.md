# Project 25 - LLM Evaluation Pipeline

Automated LLM evaluation: RAGAS metrics, LLM-as-judge, hallucination detection,
regression tracking, and a **prompt–eval loop** (change prompt → re-score → compare).

## Architecture

```
Frontend :3000  →  Backend :8000  →  Eval Service :8001  →  Ollama :11434
  React/MUI        FastAPI/httpx      RAGAS / LLM judge      llama3.2 (local)
                                      Prompt–eval loop
```

## Features
- RAGAS-style evaluation (faithfulness, answer relevancy, context recall/precision)
- LLM-as-judge scoring
- Hallucination detection
- Regression tracking across runs
- **Prompt–eval loop**: fixed eval set → generate with prompt A/B → compare aggregates

## Prompt–Eval Loop

1. Open the **Prompt–Eval Loop** tab
2. Edit the generation template (`{context}`, `{question}`)
3. Click **Run Prompt → Eval** (uses the fixed sample set under `eval-service/data/`)
4. Run a second prompt with a new label
5. **Compare** experiment IDs to see improved / regressed metrics + recommendation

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

## Tests
```bash
cd eval-service && pip install pytest pydantic-settings && pytest ../tests/eval-service -v
cd backend && pip install -r requirements.txt pytest httpx && pytest ../tests/backend -v
```
