# Project 30 - LLM Alignment with DPO

Extends Project 19 (SFT + QLoRA) with a Direct Preference Optimization (DPO) alignment step.
Teaches the model to prefer helpful, harmless responses using preference pairs — no reward model needed.

## Architecture

```
Frontend :3000  →  Backend :8000  →  Training Service :8001
  React/MUI        FastAPI/httpx      SFT → DPO pipeline + inference compare
```

## What's Different from Project 19 (SFT)

| Feature | Project 19 (SFT) | Project 30 (DPO) |
|---------|----------------|-----------------|
| Objective | Next-token prediction | Preference: chosen > rejected |
| Goal | Learn task format | Learn human preferences (helpful, safe) |
| Data | Instruction-response pairs | Preference pairs (good vs bad response) |
| Method | SFTTrainer | DPOTrainer (TRL) |

## Stack

| Layer | Tools |
|-------|-------|
| Fine-tuning | PEFT, TRL (SFTTrainer + DPOTrainer), bitsandbytes |
| Base model | TinyLlama/TinyLlama-1.1B-Chat-v1.0 |
| SFT dataset | tatsu-lab/alpaca (500 samples) |
| DPO dataset | Anthropic/hh-rlhf (500 preference pairs) |
| Backend | FastAPI, httpx |
| Frontend | React, MUI, Recharts |

## Local Run

```bash
# GPU strongly recommended. CPU fallback works but is slow.

# Terminal 1 - Training Service
cd training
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

## Usage

1. Click **Start SFT** — trains TinyLlama on Alpaca (instruction tuning)
2. Click **Start DPO** — aligns SFT model on HH-RLHF preference pairs
3. Enter a prompt → **Compare** — see responses from base / SFT / DPO side-by-side

## API

```
POST /api/v1/train/sft       → start SFT training (background thread)
POST /api/v1/train/dpo       → start DPO training (requires SFT adapter)
GET  /api/v1/train/status    → { stage, progress, loss, error }
POST /api/v1/train/compare   → { prompt } → { base_ollama, sft_model, dpo_model }
```

## Docker

```bash
docker-compose up --build
```

## Key concepts: DPO vs PPO/RLHF, preference datasets, TRL DPOTrainer, alignment evaluation
