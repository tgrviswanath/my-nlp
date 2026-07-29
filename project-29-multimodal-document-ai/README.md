# Project 29 - Multimodal Document AI

Processes documents containing text, images, tables, and charts using a vision LLM (LLaVA via Ollama). Enables visual Q&A over mixed-content PDFs and images — going beyond OCR to actual visual understanding.

## Architecture

```
Frontend :3000  →  Backend :8000  →  Multimodal Service :8001
  React/MUI        FastAPI/httpx      LLaVA + PyMuPDF + FAISS + Ollama
```

## Stack

| Layer | Tools |
|-------|-------|
| Vision LLM | Ollama LLaVA (image understanding) |
| Text LLM | Ollama llama3.2 (Q&A generation) |
| Document parsing | PyMuPDF (PDF text + image extraction) |
| Embeddings + Search | sentence-transformers + FAISS |
| Backend | FastAPI, httpx |
| Frontend | React, MUI |

## Local Run

```bash
# Prerequisites
ollama pull llava        # vision model (~4GB)
ollama pull llama3.2     # text LLM

# Terminal 1 - Multimodal Service
cd multimodal-service
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001

# Terminal 2 - Backend
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Terminal 3 - Frontend
cd frontend && npm install && npm start
```

## Docker

```bash
# Ollama must be running on host first
docker-compose up --build
```

## API

```
POST /api/v1/upload  → upload PDF/PNG/JPG, index text + image descriptions
POST /api/v1/ask     → { question } → { answer, sources }
GET  /api/v1/stats   → { total_chunks, documents }
```

## Key concepts: Vision LLMs, multimodal embeddings, LLaVA, mixed-content document processing
