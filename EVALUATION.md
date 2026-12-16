# Repository Self-Evaluation — my-nlp

Honest assessment of this **learning / interview-prep** NLP repository (30 projects + system-design notes).

## Coverage Completeness: 9.5/10

| Area | Topics Covered | Score |
|------|----------------|-------|
| Classical NLP | TF-IDF, LogReg, NB, LinearSVC, spaCy NER, LDA/NMF | 9.5/10 |
| Transformers | BERT fine-tune, BART summarization, MarianMT | 9/10 |
| RAG fundamentals | Chunk → embed → FAISS → LLM + citations | 9/10 |
| Advanced RAG | Hybrid/BM25+RRF, HyDE, multi-query, rerank, agentic | 9/10 |
| Agentic AI | ReAct loops, tools, multi-agent supervisor | 9/10 |
| Evaluation | RAGAS-style metrics, LLM-as-judge, hallucination | 8.5/10 |
| Guardrails | Injection, PII, toxicity, topic guards | 8.5/10 |
| Observability | Langfuse-style tracing / cost notes | 8/10 |
| Fine-tuning / alignment | QLoRA SFT + DPO | 8.5/10 |
| Multimodal / speech / OCR | Whisper, TTS, Tesseract, LLaVA | 8.5/10 |
| MLOps | MLflow, drift, retrain hooks | 8/10 |
| System design | Notes in `system-design/` | 7/10 |
| Interview prep | Concepts woven into README + projects | 8.5/10 |

---

## Technical Depth: 8.5/10

### Strengths
- End-to-end path from classical NLP → RAG → agents → eval/safety/alignment
- Consistent 3-tier pattern (React → FastAPI → NLP/agent service + Docker)
- Real techniques: RRF hybrid search, HyDE, ReAct, DPO — not just wrappers
- Local-first with Ollama (no paid API required for most projects)

### Could be deeper
- Persistent vector DBs beyond local FAISS files (pgvector / Chroma as default)
- Structured function-calling tools (vs prompt-parsed `Action:`)
- Auth / multi-tenant patterns across more than one project
- Stronger automated eval CI (golden sets run on every push)

---

## Code Quality: 7.5/10

### Strengths
- Clear service boundaries; shared config via pydantic-settings
- Docker Compose + per-project README runbooks
- Project 24 upgraded with disk index persistence, API key gate, SSE streaming
- `.env.example` patterns; secrets not hard-coded as cloud keys

### Honest limits
- Many projects are **demo-grade**: in-memory stores, thin mocked tests
- Guardrails are mostly regex + optional LLM — educational, not production safety
- Nested Git for projects 01–22 still needs cleanup (gitlinks without `.gitmodules`)
- Root still has chat-log markdown clutter unrelated to the curriculum

---

## Interview Readiness: 9/10

### Coverage
- Classical ML + NLP metrics and pipelines
- RAG vs fine-tuning trade-offs
- Agentic patterns (ReAct, tools, multi-agent)
- Eval (faithfulness, judge, regression)
- Safety (injection, PII) and observability vocabulary
- Alignment (SFT vs DPO) at a practical level

---

## Real-World Applicability: 7.5/10

| Project band | Value as a learning demo |
|--------------|--------------------------|
| 01–11 Classical / intermediate | Strong portfolio basics |
| 12–22 Applied LLM / expert | Solid applied systems |
| 23–30 Agentic stack | Differentiator for AI eng roles |
| 24 Advanced RAG (upgraded) | Persistence + auth + streaming |

Appropriate for interview prep and concept demos. Not a claim that every project is production multi-tenant SaaS.

---

## Overall Score: 8.7/10

Unusually complete curriculum for a personal NLP repo. Main drag is repo hygiene (nested git) and shallow tests — not missing topics.

---

## Missing Gaps

1. **Git nesting (01–22)** — gitlinks without `.gitmodules`; fix or inline like 23–30
2. **Test depth** — most projects have 1–2 mocked API tests
3. **Auth / tenancy** — only partially addressed (e.g. project 24 API key)
4. **Managed vector DB** — still mostly FAISS files / memory
5. **Structured tool calling** — prompt parsing still common in agents
6. **Cloud deploy story** — Docker local; little Azure/AWS deploy walkthrough
7. **System design depth** — single notes file vs full design set
8. **Root cleanup** — conversation dump markdowns

---

## Progress Since Last Review

| Item | Status |
|------|--------|
| Project 24 persist + API key + SSE streaming | Done |
| Project 24 **Chroma** vector backend | Done (default; FAISS still optional) |
| Root `EVALUATION.md` | Done |
| Stronger tests (23 / 24 / 27) | Done |
| Structured JSON tool calling (project 23) | Done |
| Deploy guide (project 24 `DEPLOY.md`) | Done (guide; cloud deploy is manual) |
| Prompt–eval loop (project 25) | Done |
| Human thumbs → DPO pairs (project 30) | Done |
| Project 12 Render + Groq | Code ready; deploy deferred by owner |
| Nested Git fix (01–22) | Deferred (by owner); 23–30 already pushed |

---

## Suggested Next Steps

### Immediate
1. Fix nested Git for projects 01–22 (or document submodules properly)
2. Add root `.gitignore`; remove or ignore chat dump `.md` files
3. Push upgraded project 24 (and updated 23) to GitHub when ready

### Short-term
1. Actually deploy project 24 via `DEPLOY.md` (Azure Container Apps)
2. Run a real prompt A/B loop with Ollama and keep the winning template
3. Collect a handful of thumbs pairs, then re-run DPO with feedback enabled

### Long-term
1. pgvector or Chroma as default store for RAG projects
2. Expand `system-design/` into RAG / agents / serving design docs
