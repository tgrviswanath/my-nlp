# NLP System Design

## Designing Production NLP Systems

NLP systems have unique challenges: models are large (GBs), inference is slow, and text preprocessing is complex. Good system design is critical.

```
NLP System Architecture:
  Client Request (text input)
          ↓
  API Gateway (auth, rate limiting)
          ↓
  Text Preprocessing Service
  (tokenization, cleaning, language detection)
          ↓
  NLP Model Serving
  ├── Transformers (BERT, GPT) — heavy, GPU
  ├── Classical ML (TF-IDF + LR) — light, CPU
  └── Rules Engine — instant, no model
          ↓
  Post-processing
  (entity linking, confidence filtering, formatting)
          ↓
  Response + Caching
```

---

## Designing a Text Classification Service

```python
# Production-grade text classifier with FastAPI
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch
import redis
import hashlib
import json
from functools import lru_cache

app = FastAPI()
cache = redis.Redis(host='localhost', port=6379, decode_responses=True)

class ClassificationRequest(BaseModel):
    text: str
    model: str = "default"

class ClassificationResponse(BaseModel):
    label: str
    confidence: float
    model_version: str

# Model registry — load once, reuse
@lru_cache(maxsize=5)
def get_classifier(model_name: str):
    """Load and cache model (expensive operation)."""
    return pipeline(
        "text-classification",
        model=f"models/{model_name}",
        device=0 if torch.cuda.is_available() else -1,
        batch_size=32,
    )

def get_cache_key(text: str, model: str) -> str:
    return f"nlp:classify:{model}:{hashlib.md5(text.encode()).hexdigest()}"

@app.post("/classify", response_model=ClassificationResponse)
async def classify_text(request: ClassificationRequest):
    if len(request.text) > 10_000:
        raise HTTPException(400, "Text too long (max 10,000 chars)")

    # Check cache
    cache_key = get_cache_key(request.text, request.model)
    cached = cache.get(cache_key)
    if cached:
        return json.loads(cached)

    # Run inference
    classifier = get_classifier(request.model)
    result = classifier(request.text[:512])[0]  # Truncate to model max length

    response = ClassificationResponse(
        label=result["label"],
        confidence=round(result["score"], 4),
        model_version="1.2.0",
    )

    # Cache for 1 hour
    cache.setex(cache_key, 3600, response.json())
    return response
```

---

## Designing a RAG (Retrieval-Augmented Generation) System

```
RAG Architecture:
  User Query
      ↓
  Query Embedding (sentence-transformers)
      ↓
  Vector Search (FAISS/Pinecone/Weaviate)
  → Top-K relevant documents
      ↓
  Context Assembly
  (query + retrieved docs → prompt)
      ↓
  LLM Generation (GPT-4/Claude/Llama)
      ↓
  Response + Source Citations
```

```python
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from openai import OpenAI

class RAGSystem:
    def __init__(self, documents: list[dict]):
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        self.llm = OpenAI()
        self.documents = documents
        self.index = self._build_index(documents)

    def _build_index(self, documents: list[dict]) -> faiss.Index:
        texts = [doc["content"] for doc in documents]
        embeddings = self.embedder.encode(texts, batch_size=64, show_progress_bar=True)
        embeddings = embeddings.astype(np.float32)
        faiss.normalize_L2(embeddings)

        index = faiss.IndexFlatIP(embeddings.shape[1])  # Inner product (cosine sim)
        index.add(embeddings)
        return index

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:
        query_embedding = self.embedder.encode([query]).astype(np.float32)
        faiss.normalize_L2(query_embedding)

        scores, indices = self.index.search(query_embedding, top_k)
        return [
            {**self.documents[i], "score": float(scores[0][j])}
            for j, i in enumerate(indices[0])
            if scores[0][j] > 0.5  # Relevance threshold
        ]

    def generate(self, query: str, context_docs: list[dict]) -> dict:
        context = "\n\n".join([
            f"[Source {i+1}]: {doc['content']}"
            for i, doc in enumerate(context_docs)
        ])

        prompt = f"""Answer the question based on the provided context.
If the answer is not in the context, say "I don't have enough information."

Context:
{context}

Question: {query}

Answer:"""

        response = self.llm.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=500,
        )

        return {
            "answer": response.choices[0].message.content,
            "sources": [doc["source"] for doc in context_docs],
            "tokens_used": response.usage.total_tokens,
        }

    def query(self, question: str) -> dict:
        relevant_docs = self.retrieve(question)
        if not relevant_docs:
            return {"answer": "No relevant information found.", "sources": []}
        return self.generate(question, relevant_docs)
```

---

## Designing a Sentiment Analysis Pipeline at Scale

```
Requirements:
  - Analyze 1M customer reviews/day
  - Real-time API (< 500ms) + batch processing
  - Support 10 languages
  - Store results for analytics

Architecture:
  ┌─────────────────────────────────────────────────┐
  │              Ingestion Layer                     │
  │  Real-time API  │  Batch Upload (S3)             │
  └────────┬────────┴──────────┬──────────────────┘
           │                   │
           ▼                   ▼
    ┌─────────────┐    ┌─────────────────┐
    │  Fast Path  │    │   Batch Path    │
    │  (< 500ms)  │    │  (Spark + GPU)  │
    │  BERT-tiny  │    │  BERT-large     │
    └──────┬──────┘    └────────┬────────┘
           │                    │
           └──────────┬─────────┘
                      ▼
               ┌─────────────┐
               │  Results DB │
               │ PostgreSQL  │
               │ + Analytics │
               └─────────────┘

Language detection → route to language-specific model
English: bert-base-uncased-sentiment
Spanish: bert-base-multilingual-cased
...
```

---

## LLM Serving Architecture

```
Challenges with LLMs:
  - Large models (7B params = 14GB in FP16)
  - Slow inference (1-5 tokens/sec on CPU)
  - High memory requirements
  - Variable output length

Solutions:

1. Model Quantization:
   FP32 → FP16: 2x smaller, minimal quality loss
   FP16 → INT8: 4x smaller, ~1% quality loss
   INT8 → INT4: 8x smaller, ~3% quality loss

2. Batching (vLLM / TGI):
   - Continuous batching: process multiple requests simultaneously
   - PagedAttention: efficient KV cache management
   - Throughput: 10-100x vs naive serving

3. Caching:
   - Prompt caching: same system prompt → reuse KV cache
   - Semantic caching: similar queries → return cached response
   - Exact match: identical query → instant response

4. Routing:
   Simple query → small model (Llama-3.2-1B, fast, cheap)
   Complex query → large model (GPT-4, slow, expensive)
```

```python
# Semantic caching for LLM responses
from sentence_transformers import SentenceTransformer
import numpy as np
import redis
import json

class SemanticCache:
    def __init__(self, similarity_threshold: float = 0.95):
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        self.redis = redis.Redis()
        self.threshold = similarity_threshold

    def get(self, query: str) -> str | None:
        query_embedding = self.embedder.encode([query])[0]

        # Check all cached queries for semantic similarity
        for key in self.redis.scan_iter("llm_cache:*"):
            cached = json.loads(self.redis.get(key))
            cached_embedding = np.array(cached["embedding"])

            similarity = np.dot(query_embedding, cached_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(cached_embedding)
            )

            if similarity >= self.threshold:
                return cached["response"]
        return None

    def set(self, query: str, response: str, ttl: int = 3600):
        embedding = self.embedder.encode([query])[0].tolist()
        key = f"llm_cache:{hashlib.md5(query.encode()).hexdigest()}"
        self.redis.setex(key, ttl, json.dumps({
            "query": query,
            "response": response,
            "embedding": embedding,
        }))
```

---

## Interview Q&A

### Q1: How do you handle long documents that exceed model context length?
1. **Truncation**: Simple but loses information
2. **Chunking + aggregation**: Split into chunks, classify each, aggregate (majority vote or average)
3. **Sliding window**: Overlapping chunks, merge predictions
4. **Hierarchical**: Summarize chunks first, then classify summary
5. **Longformer/BigBird**: Models designed for long sequences (4K-16K tokens)
Best practice: chunk with overlap (e.g., 512 tokens, 50-token overlap), aggregate with confidence weighting.

### Q2: How do you reduce LLM inference costs by 10x?
1. **Smaller model**: GPT-4 → GPT-4o-mini (10x cheaper, 80% quality)
2. **Caching**: Semantic cache for similar queries (30-50% cache hit rate)
3. **Prompt optimization**: Shorter prompts = fewer tokens = lower cost
4. **Batching**: Process multiple requests together
5. **Self-hosted**: Run Llama-3 locally (one-time GPU cost vs per-token pricing)
6. **Routing**: Route simple queries to cheap models, complex to expensive

### Q3: Design a real-time content moderation system
```
Requirements: Moderate 10K posts/sec, < 100ms latency

Architecture:
  Post → Fast classifier (DistilBERT, 10ms) → Score
    If score > 0.9: Auto-reject
    If score 0.5-0.9: Queue for human review
    If score < 0.5: Auto-approve

  Human review queue → Moderator dashboard
  Feedback loop → Retrain model weekly

Scale:
  10K/sec × 10ms = 100 concurrent requests
  10 GPU workers handle this easily
  Redis queue for human review backlog
```
