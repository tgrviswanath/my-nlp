# NLP Mastery - 30 Production-Grade Projects

A comprehensive NLP repository covering classical NLP, RAG, agentic AI, LLM evaluation,
guardrails, observability, multimodal AI, and LLM alignment. Progresses from beginner to
expert level. Every project uses a 3-tier microservice pattern: React frontend, FastAPI
backend, FastAPI NLP/Agent service, with Docker + docker-compose for deployment.

---

## Repository Structure

```
my-nlp/
├── project-01-sentiment-analysis-dashboard/              [Beginner]
├── project-02-text-classification-pipeline/              [Beginner]
├── project-03-resume-parser/                             [Beginner]
├── project-04-spam-detection-system/                     [Beginner]
├── project-05-language-detection-chat-log-analyzer/      [Intermediate]
├── project-06-customer-support-ticket-routing/           [Intermediate]
├── project-07-document-summarization-tool/               [Intermediate]
├── project-08-multilingual-chatbot/                      [Intermediate]
├── project-09-ner-for-finance/                           [Intermediate]
├── project-10-semantic-search-duplicate-detector/        [Intermediate]
├── project-11-document-clustering-topic-modeling/        [Advanced]
├── project-12-rag-document-qa-system/                    [Advanced]
├── project-13-resume-parsing-candidate-ranking/          [Advanced]
├── project-14-customer-support-chatbot-with-memory/      [Advanced]
├── project-15-meeting-transcript-summary-task-generator/ [Advanced]
├── project-16-misinformation-detector/                   [Advanced]
├── project-17-ocr-document-processing/                   [Expert]
├── project-18-voice-ai-assistant/                        [Expert]
├── project-19-llm-fine-tuning/                           [Expert]
├── project-20-mlops-pipeline/                            [Expert]
├── project-21-ai-contract-analysis-system/               [Expert]
├── project-22-enterprise-knowledge-assistant-capstone/   [Expert - NLP Capstone]
├── project-23-react-agent-with-tools/                    [Agentic AI]
├── project-24-advanced-rag-pipeline/                     [Agentic AI]
├── project-25-llm-evaluation-pipeline/                   [Agentic AI]
├── project-26-multi-agent-research-system/               [Agentic AI]
├── project-27-llm-guardrails-safety-layer/               [Agentic AI]
├── project-28-llm-observability-tracing/                 [Agentic AI]
├── project-29-multimodal-document-ai/                    [Agentic AI]
├── project-30-llm-alignment-dpo/                         [Agentic AI]
└── system-design/                                        [System Design]
```


---

## Common Architecture

```
Frontend :3000  ->  Backend :8000  ->  NLP/Agent Service :8001
  React + MUI       FastAPI/httpx      FastAPI + NLP/LLM libs
```

Each service is an independent Docker container. They communicate over HTTP only.

---

## Quick Start (Any Project)

```bash
# Terminal 1 - NLP/Agent Service
cd nlp-service    # folder name varies per project
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
# python train.py   <- only for projects 01, 02, 04, 06, 08, 16
uvicorn app.main:app --reload --port 8001

# Terminal 2 - Backend
cd backend && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Terminal 3 - Frontend
cd frontend && npm install && npm start
```

Or with Docker: `docker-compose up --build`

| URL                         | Service              |
|-----------------------------|----------------------|
| http://localhost:3000       | Frontend UI          |
| http://localhost:8000/docs  | Backend API docs     |
| http://localhost:8001/docs  | NLP/Agent Service    |

---

## Project Summary

| #  | Project                                    | Level        | Key Technique                              | LLM         |
|----|--------------------------------------------|--------------|--------------------------------------------|-------------|
| 01 | Sentiment Analysis Dashboard               | Beginner     | TF-IDF + Logistic Regression               | -           |
| 02 | Text Classification Pipeline               | Beginner     | TF-IDF + LinearSVC, spaCy                  | -           |
| 03 | Resume Parser                              | Beginner     | spaCy NER + PhraseMatcher                  | -           |
| 04 | Spam Detection System                      | Beginner     | NLTK + MultinomialNB                       | -           |
| 05 | Language Detection & Chat Log Analyzer     | Intermediate | langdetect + TextBlob                      | -           |
| 06 | Customer Support Ticket Routing            | Intermediate | BERT fine-tune + TF-IDF fallback           | BERT        |
| 07 | Document Summarization Tool                | Intermediate | HuggingFace BART / DistilBART              | BART        |
| 08 | Multilingual Chatbot                       | Intermediate | MarianMT + TF-IDF intent                   | MarianMT    |
| 09 | NER for Finance                            | Intermediate | spaCy + custom EntityRuler                 | -           |
| 10 | Semantic Search & Duplicate Detector       | Intermediate | sentence-transformers + FAISS + CrossEnc   | -           |
| 11 | Document Clustering & Topic Modeling       | Advanced     | LDA, NMF, KMeans, spaCy                    | -           |
| 12 | RAG Document QA System                     | Advanced     | LangChain + FAISS + Ollama                 | llama3.2    |
| 13 | Resume Parsing + Candidate Ranking         | Advanced     | spaCy + sentence-transformers ranking      | -           |
| 14 | Customer Support Chatbot with Memory       | Advanced     | LangGraph + FAISS                          | llama3.2    |
| 15 | Meeting Transcript Summary + Tasks         | Advanced     | Whisper + BART + Ollama                    | llama3.2    |
| 16 | Misinformation Detector                    | Advanced     | TF-IDF + LogReg + explainability           | -           |
| 17 | OCR Document Processing                    | Expert       | Tesseract + spaCy + FAISS                  | llama3.2    |
| 18 | Voice AI Assistant                         | Expert       | Whisper + LangGraph + Coqui TTS            | llama3.2    |
| 19 | LLM Fine-Tuning (SFT + QLoRA)              | Expert       | QLoRA + PEFT + TRL SFTTrainer              | TinyLlama   |
| 20 | MLOps Pipeline                             | Expert       | MLflow + drift detection + APScheduler     | -           |
| 21 | AI Contract Analysis System                | Expert       | spaCy + sentence-transformers risk scoring | -           |
| 22 | Enterprise Knowledge Assistant             | Expert       | FAISS + spaCy + RAG + summarization        | llama3      |
| 23 | ReAct Agent with Tools                     | Agentic AI   | LangGraph ReAct + tool use + loops         | llama3.2    |
| 24 | Advanced RAG Pipeline                      | Agentic AI   | Hybrid search + HyDE + re-ranking          | llama3.2    |
| 25 | LLM Evaluation Pipeline                    | Agentic AI   | RAGAS + LLM-as-judge + hallucination       | llama3.2    |
| 26 | Multi-Agent Research System                | Agentic AI   | Supervisor + specialist agents             | llama3.2    |
| 27 | LLM Guardrails & Safety Layer              | Agentic AI   | Input/output safety + PII + injection      | llama3.2    |
| 28 | LLM Observability & Tracing                | Agentic AI   | Langfuse tracing + cost + latency          | llama3.2    |
| 29 | Multimodal Document AI                     | Agentic AI   | Vision LLM (LLaVA) + FAISS + Ollama        | llava       |
| 30 | LLM Alignment with DPO                     | Agentic AI   | DPO fine-tuning + preference data          | TinyLlama   |


---

## Beginner - Projects 01-04

### Project 01 - Sentiment Analysis Dashboard
Classifies text as Positive or Negative using TF-IDF + Logistic Regression on NLTK Movie Reviews (~82% accuracy).

**Stack:** NLTK, TF-IDF, LogisticRegression, FastAPI, React
**Train:** `cd nlp-service && python train.py`
**API:** `POST /api/v1/predict` -> `{ label, sentiment, confidence }`
**Batch:** `POST /api/v1/predict/batch` -> `[{ label, sentiment, confidence }]`

---

### Project 02 - Text Classification Pipeline
Classifies news into 4 categories: World, Sports, Business, Technology using spaCy + TF-IDF + LinearSVC on AG News (10k samples).

**Stack:** spaCy, TF-IDF, LinearSVC, FastAPI, React + MUI
**Train:** `cd nlp-service && python train.py`
**API:** `POST /api/v1/classify` -> `{ category, confidence, top3 }`

---

### Project 03 - Resume Parser
Extracts structured data from PDF/DOCX: name, email, phone, LinkedIn, GitHub, skills, education, experience.

**Stack:** spaCy (en_core_web_sm), PyMuPDF, python-docx, regex, PhraseMatcher, FastAPI, React
**Setup:** `python -m spacy download en_core_web_sm`
**API:** `POST /api/v1/parse` -> `{ name, email, phone, linkedin, github, skills, education, experience }`

---

### Project 04 - Spam Detection System
Classifies SMS messages as spam or ham using NLTK + Naive Bayes on SMS Spam Collection (5,574 messages).

**Stack:** NLTK, MultinomialNB, TF-IDF, FastAPI, React + MUI
**Train:** `cd nlp-service && python train.py`
**API:** `POST /api/v1/predict` -> `{ label, confidence }`

---

## Intermediate - Projects 05-10

### Project 05 - Language Detection & Chat Log Analyzer
Detects language per message in multilingual chat logs with sentiment, speaker stats, and visual summaries.

**Stack:** langdetect, langid, TextBlob, NLTK, FastAPI, React + MUI + Recharts
**API:** `POST /api/v1/detect` -> `{ language, confidence }`
**API:** `POST /api/v1/analyze` -> `{ messages, summary }`

---

### Project 06 - Customer Support Ticket Routing
Routes tickets to 5 departments with SLA. Two-stage: TF-IDF + LinearSVC baseline then fine-tuned BERT.

**Stack:** HuggingFace Transformers (bert-base-uncased), TF-IDF + LinearSVC fallback, FastAPI, React
**Train:** `python train.py --stage tfidf` or `python train.py --stage bert`
**Categories:** billing (4h), technical (2h), account (8h), shipping (6h), returns (24h)

---

### Project 07 - Document Summarization Tool
Summarizes text, PDF/DOCX files, and web URLs using BART/DistilBART with auto-chunking.

**Stack:** HuggingFace Transformers (DistilBART or bart-large-cnn), PyMuPDF, python-docx, BeautifulSoup
**Models:** `sshleifer/distilbart-cnn-12-6` (~300MB, CPU-ok) or `facebook/bart-large-cnn` (~1.6GB)
**Features:** 3 input modes (text / file / URL), adjustable length, ROUGE scoring

---

### Project 08 - Multilingual FAQ Chatbot
Detects user language, classifies intent in English, generates a response, translates it back. 10+ languages.

**Stack:** langdetect, Helsinki-NLP MarianMT, TF-IDF + LinearSVC, FastAPI, React + MUI
**Languages:** English, French, Spanish, German, Italian, Portuguese, Dutch, Russian, Chinese, Arabic
**Train:** `cd nlp-service && python train.py`

---

### Project 09 - NER for Finance
Extracts financial named entities using spaCy with a custom EntityRuler for finance-specific types.

**Stack:** spaCy (en_core_web_sm) + custom EntityRuler, FastAPI, React + MUI + Recharts
**Custom entities:** TICKER, METRIC, QUARTER (on top of standard ORG, PERSON, GPE, DATE, MONEY, PERCENT)
**Setup:** `python -m spacy download en_core_web_sm`

---

### Project 10 - Semantic Search & Duplicate Detector
Bi-encoder + FAISS semantic search with CrossEncoder re-ranking. Pairwise duplicate detection.

**Stack:** sentence-transformers (all-MiniLM-L6-v2), FAISS (IndexFlatIP), CrossEncoder (ms-marco-MiniLM-L-6-v2)
**Note:** Models auto-download ~90MB on first request - no training needed.

---

## Advanced - Projects 11-16

### Project 11 - Document Clustering & Topic Modeling
Unsupervised document analysis: LDA topic modeling, NMF topic modeling, KMeans on TF-IDF vectors.

**Stack:** scikit-learn (LDA, NMF, KMeans, TF-IDF), Gensim, spaCy, FastAPI, React + MUI
**Setup:** `python -m spacy download en_core_web_sm`

---

### Project 12 - RAG Document QA System
Upload PDF/DOCX/TXT and ask questions using LangChain + FAISS + Ollama with source citations.

**Stack:** LangChain, FAISS, sentence-transformers, PyMuPDF, python-docx, Ollama (llama3.2)
**Pipeline:** upload -> chunk (500 chars, 50 overlap) -> embed -> FAISS -> top-4 -> Ollama -> answer + citations
**Prereq:** `ollama pull llama3.2 && ollama serve`

---

### Project 13 - Resume Parsing + Candidate Ranking
Parse multiple resumes and rank candidates against a job description by cosine similarity.

**Stack:** spaCy, sentence-transformers, PyMuPDF, python-docx, scikit-learn, FastAPI, React
**Features:** Extracts name, contact, skills (50+), education, experience. Ranks by semantic similarity.

---

### Project 14 - Customer Support Chatbot with Memory
LangGraph agent (retrieve -> generate) with FAISS KB and per-session conversation memory.

**Stack:** LangGraph, FAISS, sentence-transformers, Ollama (llama3.2)
**Note:** Uses linear 2-node LangGraph graph. See Project 23 for full agentic patterns with loops.
**Prereq:** `ollama pull llama3.2`

---

### Project 15 - Meeting Transcript Summary & Task Generator
Audio -> Whisper -> BART summary -> Ollama structured action items (regex fallback).

**Stack:** OpenAI Whisper (base ~140MB), facebook/bart-large-cnn (~1.6GB), Ollama (llama3.2)
**Supports:** MP3, WAV, MP4, M4A, OGG, FLAC, WEBM
**Note:** 16GB RAM recommended for BART + Whisper together.

---

### Project 16 - Misinformation Detector
Fake vs real news with TF-IDF + LogReg + keyword explainability (red = fake signal, green = real).

**Stack:** scikit-learn (TF-IDF + LogisticRegression), FastAPI, React + MUI
**Dataset:** WELFake (72k articles, trains ~2 min on CPU)
**Train:** `cd nlp-service && python train.py`

---

## Expert - Projects 17-22

### Project 17 - OCR Document Processing
Tesseract OCR + OpenCV preprocessing -> spaCy NER -> FAISS semantic Q&A + Ollama.

**Stack:** Tesseract, OpenCV, PyMuPDF, spaCy, sentence-transformers, FAISS, Ollama (llama3.2)
**3-tab UI:** Upload -> Results & Entities -> Ask Questions
**Prereq:** Install Tesseract separately (Windows: UB-Mannheim installer)

---

### Project 18 - Voice AI Assistant
Voice -> Whisper STT -> LangGraph agent (FAISS KB + Ollama) -> Coqui TTS spoken response.

**Stack:** Whisper, sentence-transformers + FAISS, LangGraph, Ollama (llama3.2), Coqui TTS
**API:** `/transcribe` | `/ask` | `/speak` | `/voice-ask`
**Prereq:** `ollama pull llama3.2`

---

### Project 19 - LLM Fine-Tuning (SFT + QLoRA)
QLoRA fine-tuning of TinyLlama-1.1B on Alpaca with live loss dashboard and inference comparison.

**Stack:** PEFT, TRL SFTTrainer, bitsandbytes (4-bit GPU), Ollama fallback (CPU)
**Config:** TinyLlama-1.1B | QLoRA rank 8, alpha 16 | Alpaca 500 samples | 1 epoch | LR 2e-4
**Note:** See Project 30 for DPO alignment step on top of SFT.

---

### Project 20 - MLOps Pipeline
Experiment tracking, model versioning, drift detection, auto-retraining - all in a UI.

**Stack:** MLflow 2.10, APScheduler, scikit-learn, FastAPI, React + MUI + Recharts
**API:** `/train` | `/predict` | `/experiments` | `/versions` | `/metrics` | `/drift`

---

### Project 21 - AI Contract Analysis System
Clause extraction, risk scoring (15 patterns), party detection, obligation identification, contract comparison.

**Stack:** spaCy, sentence-transformers, scikit-learn, PyMuPDF, python-docx
**API:** `/analyze` | `/contracts` | `/contracts/{id}` | `/compare`

---

### Project 22 - Enterprise Knowledge Assistant (NLP Capstone)
Full-stack enterprise RAG: multi-doc ingestion, semantic search, RAG Q&A with memory, NER, summarization.

**Stack:** FAISS, sentence-transformers, spaCy, Ollama (llama3), PyMuPDF, python-docx
**API:** `/ingest` | `/search` | `/ask` | `/sessions` | `/ner` | `/summarize` | `/summarize-doc`


---

## Agentic AI - Projects 23-30

These 8 projects cover the production AI stack that is missing from standard NLP curricula
but expected in every AI engineering role in 2025-26.

---

### Project 23 - ReAct Agent with Tools
The first true agentic AI project. LangGraph with real ReAct (Reason + Act) loops, tool use,
conditional routing - the agent decides which tool to call, observes the result, and loops.

**What makes this different from Projects 14 and 18:**
- LangGraph graph has conditional edges and cycles - it can loop back
- LLM dynamically decides which tool to call at each step
- Agent observes tool output and decides: call another tool or respond
- Supports multi-step reasoning (e.g. search -> calculate -> format -> respond)

**Stack:** LangGraph, Ollama (llama3.2), sentence-transformers + FAISS, DuckDuckGo search
**Service folder:** `agent-service`

**Tools available:**

| Tool            | What it does                          |
|-----------------|---------------------------------------|
| web_search      | DuckDuckGo search (no API key needed) |
| calculator      | Safe math expression evaluator        |
| document_lookup | FAISS search over loaded documents    |
| summarize       | Summarize a long text chunk           |
| get_current_date| Returns current date/time             |

**Graph:**
```
user_input
    |
[reason_node]  <- LLM decides: call tool OR respond
    |                               |
[tool_node]                      [END]
    |
(loops back to reason_node until done)
```

**API:**
```
POST /api/v1/chat  -> { answer, steps: [{thought, tool, input, observation}], iterations }
GET  /api/v1/tools -> list available tools
POST /api/v1/docs  -> ingest document into agent knowledge
```

**Local Run:**
```bash
# Prereq: ollama pull llama3.2
cd agent-service && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

**Key concepts:** ReAct loop, tool use, conditional edges, agent stopping conditions, human-in-the-loop

---

### Project 24 - Advanced RAG Pipeline
Upgrades naive RAG (Project 12) to production-grade with 5 advanced retrieval techniques.

| Feature         | Project 12 (Naive RAG)   | Project 24 (Advanced RAG)                  |
|-----------------|--------------------------|--------------------------------------------|
| Search          | Dense only (FAISS)       | Hybrid: Dense + BM25 keyword               |
| Query           | Raw user query           | HyDE: generate hypothetical answer first   |
| Retrieval       | Single pass              | Multi-query: 3 variants merged             |
| Chunking        | Fixed 500 chars          | Parent-child: small retrieve, parent return|
| RAG type        | Pipeline RAG             | Agentic RAG: agent decides when to re-retrieve|

**Stack:** FAISS, rank-bm25, sentence-transformers, LangGraph, Ollama (llama3.2), LangChain
**Service folder:** `rag-service`

**API:**
```
POST /api/v1/ingest   -> { chunks_added, doc_id }
POST /api/v1/ask      -> { answer, sources, retrieval_stats, technique_used }
POST /api/v1/compare  -> run same query with all techniques, return side-by-side
GET  /api/v1/stats    -> index stats
```

**Key concepts:** Hybrid search, RRF fusion, HyDE, multi-query retrieval, parent-child indexing

---

### Project 25 - LLM Evaluation Pipeline
Complete evaluation framework for RAG and LLM outputs using RAGAS, LLM-as-judge, and
hallucination detection with a regression dashboard.

**Evaluation methods:**

| Method            | What it measures                          | Tool        |
|-------------------|-------------------------------------------|-------------|
| Faithfulness      | Does answer stick to retrieved context?   | RAGAS       |
| Answer Relevancy  | Is the answer relevant to the question?   | RAGAS       |
| Context Recall    | Did retrieval find the right chunks?      | RAGAS       |
| Context Precision | Are retrieved chunks actually used?       | RAGAS       |
| LLM-as-judge      | Overall quality score 1-5 with reasoning  | Ollama      |
| Hallucination     | Claims not supported by context           | Custom      |
| ROUGE-L           | Overlap vs reference answer               | rouge-score |
| BERTScore         | Semantic similarity vs reference          | bert-score  |

**Stack:** RAGAS, bert-score, rouge-score, Ollama (llama3.2 as judge), sentence-transformers
**Service folder:** `eval-service`

**API:**
```
POST /api/v1/evaluate         -> run full eval on uploaded test set (CSV/JSON)
POST /api/v1/evaluate/single  -> evaluate one question-answer pair
GET  /api/v1/runs             -> list all eval runs
GET  /api/v1/runs/{id}        -> detailed results for a run
POST /api/v1/judge            -> LLM-as-judge score for any text pair
```

**Key concepts:** RAGAS metrics, LLM-as-judge, hallucination scoring, eval regression testing

---

### Project 26 - Multi-Agent Research System
Supervisor-worker multi-agent system. A planner agent breaks a research question into
sub-tasks, routes to specialist agents, and synthesizes a final report.

**Agents:**

| Agent        | Role                              | Tools                        |
|--------------|-----------------------------------|------------------------------|
| Supervisor   | Plans, routes, synthesizes        | LLM planning                 |
| Researcher   | Finds information                 | DuckDuckGo search, FAISS     |
| Writer       | Drafts structured content         | LLM generation               |
| Fact Checker | Verifies claims against sources   | Source comparison            |
| Critic       | Reviews quality, scores 1-5       | LLM evaluation               |

**Stack:** LangGraph (multi-agent), Ollama (llama3.2), DuckDuckGo, FAISS, sse-starlette
**Service folder:** `agent-service`

**API:**
```
POST /api/v1/research       -> start research task (returns task_id)
GET  /api/v1/research/{id}  -> result + full agent traces
GET  /api/v1/stream/{id}    -> SSE stream of live agent activity
GET  /api/v1/agents         -> list configured agents
```

**Key concepts:** Multi-agent orchestration, supervisor pattern, LangGraph subgraphs, SSE streaming

---

### Project 27 - LLM Guardrails & Safety Layer
Reusable safety middleware with 6 protection layers between user input and any LLM.

**Safety layers:**

| Layer              | What it catches                          | Method                        |
|--------------------|------------------------------------------|-------------------------------|
| Prompt injection   | "Ignore previous instructions..."        | regex + classifier            |
| Jailbreak detection| Role-play attacks, DAN prompts           | pattern matching + LLM check  |
| Topic guardrail    | Off-domain questions                     | intent classifier             |
| PII detection      | Email, phone, SSN, credit card           | regex + spaCy NER             |
| PII redaction      | Replace PII with [REDACTED]              | regex substitution            |
| Toxicity filter    | Hate speech, threats, explicit content   | HuggingFace classifier        |

**Stack:** spaCy, HuggingFace toxicity classifier, Ollama (llama3.2), FastAPI, React + MUI
**Service folder:** `guardrails-service`

**API:**
```
POST /api/v1/check          -> { safe, violations, redacted_input }
POST /api/v1/chat           -> guarded chat (check input -> LLM -> check output)
GET  /api/v1/violations     -> violation log
POST /api/v1/config/topics  -> update allowed topics
```

**Key concepts:** Prompt injection, jailbreaks, PII handling, layered defense in production LLM systems

---

### Project 28 - LLM Observability & Tracing
Instruments an LLM application end-to-end with Langfuse. Every LLM call, retrieval step,
and agent node is logged with inputs, outputs, latency, token count, and cost.

**What gets traced:**

| Event          | Captured data                                              |
|----------------|------------------------------------------------------------|
| LLM call       | model, prompt, response, tokens, latency, cost             |
| Retrieval step | query, chunks returned, scores, latency                    |
| Full trace     | end-to-end: user query to final answer, total cost         |

**Stack:** Langfuse (open source, self-hosted via Docker), Ollama (llama3.2), LangChain
**Service folder:** `llm-service`

**API:**
```
POST /api/v1/ingest    -> ingest document
POST /api/v1/ask       -> traced RAG + agent call
GET  /api/v1/cost      -> cost report by model, day, user
GET  /api/v1/traces    -> list recent traces with summary stats
```

**Local Run:**
```bash
# Step 1 - Start Langfuse (self-hosted)
docker-compose up langfuse -d
# Langfuse UI: http://localhost:3001

# Step 2 - LLM Service
cd llm-service && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
# Add Langfuse keys to .env
uvicorn app.main:app --reload --port 8001
```

**Key concepts:** LLM tracing, span-based observability, token cost tracking, Langfuse

---

### Project 29 - Multimodal Document AI
Processes documents containing text, images, tables, and charts using a vision LLM (LLaVA).
Goes beyond OCR to actual visual understanding of image content.

| Feature  | Project 17 (OCR)         | Project 29 (Multimodal)                  |
|----------|--------------------------|------------------------------------------|
| Engine   | Tesseract (text only)    | LLaVA vision LLM (understands images)    |
| Images   | Extracts text via OCR    | Describes and understands image content  |
| Tables   | OCR text extraction      | Visual table parsing by vision model     |
| Charts   | Not supported            | Reads and interprets charts visually     |

**Stack:** Ollama (llava + llama3.2), PyMuPDF, sentence-transformers, FAISS, Pillow
**Service folder:** `multimodal-service`

**API:**
```
POST /api/v1/upload  -> process document (indexes text + image descriptions)
POST /api/v1/ask     -> multimodal Q&A
GET  /api/v1/stats   -> { total_chunks, documents }
```

**Local Run:**
```bash
# Prereq: ollama pull llava && ollama pull llama3.2
cd multimodal-service && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

**Key concepts:** Vision LLMs, multimodal embeddings, LLaVA, mixed-content document processing

---

### Project 30 - LLM Alignment with DPO
Extends Project 19 (SFT + QLoRA) with DPO alignment. Teaches the model to prefer helpful,
harmless responses using preference pairs - no separate reward model needed.

| Feature   | Project 19 (SFT)              | Project 30 (DPO)                       |
|-----------|-------------------------------|----------------------------------------|
| Objective | Next-token prediction         | Preference: chosen > rejected          |
| Goal      | Learn task format             | Learn human preferences                |
| Data      | Instruction-response pairs    | Preference pairs (good vs bad)         |
| Method    | SFTTrainer                    | DPOTrainer (TRL)                       |

**Stack:** TRL (SFTTrainer + DPOTrainer), PEFT, bitsandbytes, Anthropic/hh-rlhf dataset
**Service folder:** `training`

**Pipeline:**
```
Step 1 - SFT: TinyLlama + QLoRA on Alpaca (500 samples) -> outputs/sft-adapter/
Step 2 - DPO: Load SFT model, train on HH-RLHF preference pairs
Step 3 - Compare: base vs SFT vs DPO side-by-side in UI
```

**API:**
```
POST /api/v1/train/sft     -> start SFT training (background thread)
POST /api/v1/train/dpo     -> start DPO training (requires SFT adapter)
GET  /api/v1/train/status  -> { stage, progress, loss, error }
POST /api/v1/train/compare -> { prompt } -> { base_ollama, sft_model, dpo_model }
```

**Local Run:**
```bash
# GPU strongly recommended. CPU fallback available but slow.
cd training && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

**Key concepts:** DPO vs PPO/RLHF, preference datasets, TRL DPOTrainer, alignment evaluation


---

## Tech Stack Overview

| Category          | Tools                                                               |
|-------------------|---------------------------------------------------------------------|
| Classical NLP     | NLTK, spaCy, scikit-learn (TF-IDF, LogReg, LinearSVC, NaiveBayes)  |
| Transformers      | HuggingFace (BERT, DistilBART, BART-large-cnn, MarianMT)            |
| LLM / Agents      | Ollama (llama3 / llama3.2 / llava), LangChain, LangGraph, TRL       |
| Embeddings/Search | sentence-transformers (all-MiniLM-L6-v2, CrossEncoder), FAISS, BM25 |
| Fine-tuning       | PEFT, TRL (SFTTrainer, DPOTrainer), bitsandbytes (QLoRA 4-bit)      |
| Evaluation        | RAGAS, bert-score, rouge-score, LLM-as-judge                        |
| Guardrails        | spaCy NER (PII), HuggingFace toxicity classifier, regex patterns    |
| Observability     | Langfuse (self-hosted), token cost tracking, latency tracing        |
| Speech            | OpenAI Whisper (STT), Coqui TTS                                     |
| OCR / Vision      | Tesseract, OpenCV, LLaVA (vision LLM), PyMuPDF                      |
| MLOps             | MLflow 2.10, APScheduler, drift detection                           |
| Backend           | FastAPI, httpx, pydantic-settings                                   |
| Frontend          | React 18, MUI, Recharts, axios                                      |
| DevOps            | Docker, docker-compose, GitHub Actions                              |

---

## Prerequisites by Project Group

| Projects                             | Extra Setup Required                              |
|--------------------------------------|---------------------------------------------------|
| 01-05, 09-11, 13, 16, 20-21          | Python 3.12+, Node.js                             |
| 06-08                                | + HuggingFace Transformers (auto-download)        |
| 12, 14, 17, 18, 22-28                | + Ollama (`ollama pull llama3.2 && ollama serve`) |
| 15                                   | + Ollama + 16GB RAM recommended                   |
| 17                                   | + Tesseract OCR (Windows: UB-Mannheim installer)  |
| 18                                   | + Coqui TTS (auto-downloads ~100MB)               |
| 19, 30                               | + GPU recommended (CPU fallback available)        |
| 28                                   | + Langfuse via Docker (`docker-compose up langfuse`) |
| 29                                   | + `ollama pull llava` (~4GB vision model)         |

---

## Study Plan

### 30-Day Plan - NLP Foundations (Projects 01-10)
| Days  | Focus                                       | Projects     |
|-------|---------------------------------------------|--------------|
| 1-7   | Text classification, basic NLP pipelines    | 01, 02, 04   |
| 8-14  | Information extraction, NER                 | 03, 09       |
| 15-21 | Semantic search, embeddings                 | 10           |
| 22-30 | Language detection, multilingual, summarize | 05, 07, 08   |

### 60-Day Plan - Applied NLP & LLMs (Projects 11-22)
| Days  | Focus                                  | Projects  |
|-------|----------------------------------------|-----------|
| 31-38 | Ticket routing, BERT fine-tuning       | 06        |
| 39-45 | RAG systems, topic modeling            | 11, 12    |
| 46-52 | Chatbots with memory, LangGraph basics | 14        |
| 53-60 | Audio pipelines, OCR, voice AI         | 15, 17, 18|

### 90-Day Plan - Expert NLP (Projects 19-22)
| Days  | Focus                                  | Projects  |
|-------|----------------------------------------|-----------|
| 61-67 | LLM fine-tuning (QLoRA)                | 19        |
| 68-73 | MLOps, model registry, drift           | 20        |
| 74-79 | Legal NLP, contract analysis           | 21        |
| 80-90 | Enterprise RAG capstone                | 22        |

### 120-Day Plan - Agentic AI (Projects 23-30)
| Days    | Focus                                  | Projects  |
|---------|----------------------------------------|-----------|
| 91-97   | ReAct agents, tool use, loops          | 23        |
| 98-104  | Advanced RAG, hybrid search, HyDE      | 24        |
| 105-111 | LLM evaluation, RAGAS, LLM-as-judge    | 25        |
| 112-118 | Multi-agent systems, supervisor pattern| 26        |
| 119-124 | Guardrails, PII, safety layers         | 27        |
| 125-128 | Observability, tracing, cost tracking  | 28        |
| 129-133 | Multimodal AI, vision LLM              | 29        |
| 134-140 | DPO alignment, preference fine-tuning  | 30        |

---

## Coverage vs Industry Requirements (2025-26)

| Topic                                     | Status   | Projects         |
|-------------------------------------------|----------|------------------|
| Classical NLP (TF-IDF, NER, classification)| Complete | 01-11            |
| RAG fundamentals                          | Complete | 12, 14, 17, 22   |
| LLM fine-tuning (SFT, QLoRA)              | Complete | 19               |
| MLOps (tracking, versioning, drift)       | Complete | 20               |
| Speech (STT, TTS)                         | Complete | 15, 18           |
| OCR                                       | Complete | 17               |
| Agentic AI - ReAct, tool use, loops       | Complete | 23               |
| Advanced RAG (hybrid, HyDE, agentic)      | Complete | 24               |
| LLM Evaluation (RAGAS, LLM-as-judge)      | Complete | 25               |
| Multi-agent systems                       | Complete | 26               |
| Guardrails and safety                     | Complete | 27               |
| LLM Observability and tracing             | Complete | 28               |
| Multimodal AI (vision LLM)                | Complete | 29               |
| LLM Alignment (DPO)                       | Complete | 30               |

---

## System Design

The `system-design/` folder covers production-grade NLP and AI architecture:

- Text classification service: FastAPI + ONNX, sub-500ms inference
- RAG system design: embedding -> hybrid search -> reranking -> LLM generation
- Agentic system design: ReAct loop, tool registry, memory, guardrails, tracing
- LLM serving: vLLM, continuous batching, quantization, semantic caching
- Scaling: batching (32 texts = 10x throughput), GPU workers
- Cost optimization: model routing, prompt compression, semantic cache
- Content moderation: fast classifier -> human review queue -> feedback loop

---

## Interview Preparation

### NLP Foundations
- Transformer architecture: attention, positional encoding, encoder vs decoder
- Fine-tuning: full fine-tuning vs LoRA/QLoRA - when to use each
- RAG vs fine-tuning: RAG for dynamic knowledge, fine-tuning for style/domain
- Metrics: BLEU, ROUGE, BERTScore, perplexity - what they measure and their limits

### Agentic AI
- ReAct pattern: Reason, Act, Observe loop and stopping conditions
- Tool use: how LLMs select tools via function calling and structured output
- Multi-agent: supervisor pattern, agent-to-agent communication, shared memory
- Agentic RAG: when to re-retrieve, query rewriting, iterative retrieval

### Production AI
- Hallucination mitigation: RAG grounding, confidence thresholds, self-consistency
- Evaluation: RAGAS faithfulness/relevancy, LLM-as-judge, regression testing
- Guardrails: prompt injection, PII, jailbreaks, topic enforcement, output validation
- Observability: trace every LLM call, token cost, latency per component
- LLM cost reduction: smaller models, caching, batching, self-hosted Ollama
- Alignment: SFT vs DPO vs PPO - trade-offs, when to use each
