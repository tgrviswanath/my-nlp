import json

import ollama
from fastapi import APIRouter, File, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.core.agentic_rag import agentic_query
from app.core.config import settings
from app.core.hybrid_search import hybrid_search
from app.core.hyde import hyde_search
from app.core.multi_query import multi_query_search
from app.core.reranker import rerank
from app.core.store import add_document, ensure_loaded, get_stats

router = APIRouter(prefix="/api/v1", tags=["rag"])


class IngestInput(BaseModel):
    text: str
    source: str = "doc"


class QueryInput(BaseModel):
    question: str
    strategy: str = "hybrid"  # hybrid | hyde | multi_query | agentic
    rerank: bool = True


def _retrieve(body: QueryInput) -> tuple[list[dict], dict]:
    """Run retrieval (+ optional rerank). Returns (chunks, extra_info)."""
    ensure_loaded()
    q = body.question
    extra_info: dict = {}

    if body.strategy == "agentic":
        # Agentic path generates its own answer; retrieval is internal
        return [], {}

    if body.strategy == "hyde":
        hyde_result = hyde_search(q)
        chunks = hyde_result["results"]
        extra_info["hypothetical_doc"] = hyde_result["hypothetical_doc"]
    elif body.strategy == "multi_query":
        mq_result = multi_query_search(q)
        chunks = mq_result["results"]
        extra_info["queries_used"] = mq_result["queries_used"]
    else:
        chunks = hybrid_search(q)

    if body.rerank and chunks:
        chunks = rerank(q, chunks, top_k=4)

    return chunks, extra_info


def _generate_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return "No documents found. Please add documents first."
    context = "\n\n".join(f"[{i+1}] {c['text']}" for i, c in enumerate(chunks[:4]))
    prompt = (
        f"Answer the question based on the context below. Be concise and accurate.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp["message"]["content"].strip()
    except Exception:
        return f"[Ollama unavailable] Top chunk: {chunks[0]['text'][:300]}"


def _stream_answer(question: str, chunks: list[dict]):
    """Yield answer token strings from Ollama (or a fallback string)."""
    if not chunks:
        yield "No documents found. Please add documents first."
        return

    context = "\n\n".join(f"[{i+1}] {c['text']}" for i, c in enumerate(chunks[:4]))
    prompt = (
        f"Answer the question based on the context below. Be concise and accurate.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"
    )
    try:
        stream = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
        )
        for part in stream:
            token = part.get("message", {}).get("content", "")
            if token:
                yield token
    except Exception:
        yield f"[Ollama unavailable] Top chunk: {chunks[0]['text'][:300]}"


def _source_payload(chunks: list[dict], strategy: str) -> list[dict]:
    return [
        {
            "text": c["text"][:300],
            "source": c["source"],
            "score": c.get("rerank_score", c.get("score", 0)),
            "method": c.get("method", strategy),
        }
        for c in chunks
    ]


@router.post("/rag/ingest")
def ingest(body: IngestInput):
    """Add a document to the knowledge base (persisted to disk)."""
    return add_document(body.text, body.source)


@router.post("/rag/upload")
async def upload(file: UploadFile = File(...)):
    """Upload a .txt file and index it."""
    content = await file.read()
    text = content.decode("utf-8", errors="ignore")
    return add_document(text, source=file.filename)


@router.post("/rag/query")
def rag_query(body: QueryInput):
    """Run RAG with the chosen strategy and return answer + sources."""
    q = body.question

    if body.strategy == "agentic":
        result = agentic_query(q)
        return {
            "question": q,
            "answer": result["answer"],
            "sources": result["chunks"],
            "strategy": "agentic",
            "retries": result["retries"],
            "rewritten_question": result.get("rewritten_question", ""),
        }

    chunks, extra_info = _retrieve(body)
    answer = _generate_answer(q, chunks)

    return {
        "question": q,
        "answer": answer,
        "sources": _source_payload(chunks, body.strategy),
        "strategy": body.strategy,
        "reranked": body.rerank,
        **extra_info,
    }


@router.post("/rag/query/stream")
def rag_query_stream(body: QueryInput):
    """
    SSE stream for RAG answers.

    Events:
      - meta: JSON with strategy/sources/extras (sent first)
      - token: answer text chunk
      - done: stream finished
      - error: failure message
    """
    if body.strategy == "agentic":
        # Agentic graph is multi-step; stream final answer as one/few tokens after run
        def agentic_gen():
            try:
                result = agentic_query(body.question)
                meta = {
                    "question": body.question,
                    "strategy": "agentic",
                    "sources": result["chunks"],
                    "retries": result["retries"],
                    "rewritten_question": result.get("rewritten_question", ""),
                }
                yield f"event: meta\ndata: {json.dumps(meta)}\n\n"
                answer = result.get("answer") or ""
                # Chunk for smoother UI typing
                step = 24
                for i in range(0, len(answer), step):
                    yield f"event: token\ndata: {json.dumps(answer[i:i+step])}\n\n"
                yield "event: done\ndata: {}\n\n"
            except Exception as e:
                yield f"event: error\ndata: {json.dumps(str(e))}\n\n"

        return StreamingResponse(agentic_gen(), media_type="text/event-stream")

    chunks, extra_info = _retrieve(body)
    meta = {
        "question": body.question,
        "strategy": body.strategy,
        "reranked": body.rerank,
        "sources": _source_payload(chunks, body.strategy),
        **extra_info,
    }

    def gen():
        try:
            yield f"event: meta\ndata: {json.dumps(meta)}\n\n"
            for token in _stream_answer(body.question, chunks):
                yield f"event: token\ndata: {json.dumps(token)}\n\n"
            yield "event: done\ndata: {}\n\n"
        except Exception as e:
            yield f"event: error\ndata: {json.dumps(str(e))}\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream")


@router.post("/rag/compare")
def compare_strategies(body: QueryInput):
    """Run all strategies on the same question and return side-by-side results."""
    results = {}
    for strategy in ["hybrid", "hyde", "multi_query"]:
        try:
            modified = QueryInput(
                question=body.question, strategy=strategy, rerank=True
            )
            results[strategy] = rag_query(modified)
        except Exception as e:
            results[strategy] = {"error": str(e)}
    return {"question": body.question, "comparison": results}


@router.get("/rag/stats")
def stats():
    return get_stats()
