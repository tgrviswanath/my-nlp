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
2. Enter a prompt → **Compare** — see responses from base / SFT / DPO side-by-side
3. **👍 / 👎** answers — when the same prompt has an up and a down, a DPO pair is saved
4. Click **Start DPO** — aligns on HH-RLHF **plus** human preference pairs (`USE_FEEDBACK_FOR_DPO`)

## Human feedback → DPO

| Action | Effect |
|--------|--------|
| 👍 on a model answer | Mark as *chosen* candidate |
| 👎 on another answer (same prompt) | Mark as *rejected* → pair written to `training/data/` |
| Start DPO | Merges feedback pairs ahead of HH-RLHF samples |

## API

```
POST /api/v1/train/sft              → start SFT training (background thread)
POST /api/v1/train/dpo              → start DPO training (requires SFT adapter)
GET  /api/v1/train/status           → { stage, progress, loss, error }
POST /api/v1/train/compare          → { prompt } → { base_ollama, sft_model, dpo_model }
POST /api/v1/train/feedback         → { prompt, model, response, rating: up|down }
GET  /api/v1/train/feedback/stats   → counts + file paths
GET  /api/v1/train/feedback/pairs   → exported preference pairs
```

## Tests
```bash
cd training && pip install pytest pydantic-settings && pytest ../tests/training -v
cd backend && pip install -r requirements.txt pytest httpx && pytest ../tests/backend -v
```

## Docker

```bash
docker-compose up --build
```

## Key concepts: DPO vs PPO/RLHF, preference datasets, TRL DPOTrainer, alignment evaluation
