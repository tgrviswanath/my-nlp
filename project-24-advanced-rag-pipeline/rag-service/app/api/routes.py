import ollama
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from app.core.store import add_document, get_stats
from app.core.hybrid_search import hybrid_search
from app.core.hyde import hyde_search
from app.core.multi_query import multi_query_search
from app.core.reranker import rerank
from app.core.agentic_rag import agentic_query
from app.core.config import settings

router = APIRouter(prefix="/api/v1", tags=["rag"])


class IngestInput(BaseModel):
    text: str
    source: str = "doc"


class QueryInput(BaseModel):
    question: str
    strategy: str = "hybrid"   # hybrid | hyde | multi_query | agentic
    rerank: bool = True


def _generate_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return "No documents found. Please add documents first."
    context = "\n\n".join(f"[{i+1}] {c['text']}" for i, c in enumerate(chunks[:4]))
    prompt = (
        f"Answer the question based on the context below. Be concise and accurate.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"
    )
    try:
        resp = ollama.chat(model=settings.OLLAMA_MODEL,
                           messages=[{"role": "user", "content": prompt}])
        return resp["message"]["content"].strip()
    except Exception as e:
        return f"[Ollama unavailable] Top chunk: {chunks[0]['text'][:300]}"


@router.post("/rag/ingest")
def ingest(body: IngestInput):
    """Add a document to the knowledge base."""
    return add_document(body.text, body.source)


@router.post("/rag/upload")
async def upload(file: UploadFile = File(...)):
    """Upload a .txt file and index it."""
    import io
    content = await file.read()
    text = content.decode("utf-8", errors="ignore")
    return add_document(text, source=file.filename)


@router.post("/rag/query")
def rag_query(body: QueryInput):
    """Run RAG with the chosen strategy and return answer + sources."""
    q = body.question
    extra_info = {}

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

    # Retrieve based on strategy
    if body.strategy == "hyde":
        hyde_result = hyde_search(q)
        chunks = hyde_result["results"]
        extra_info["hypothetical_doc"] = hyde_result["hypothetical_doc"]

    elif body.strategy == "multi_query":
        mq_result = multi_query_search(q)
        chunks = mq_result["results"]
        extra_info["queries_used"] = mq_result["queries_used"]

    else:  # default: hybrid
        chunks = hybrid_search(q)

    # Optional reranking
    if body.rerank and chunks:
        chunks = rerank(q, chunks, top_k=4)

    answer = _generate_answer(q, chunks)

    return {
        "question": q,
        "answer": answer,
        "sources": [
            {"text": c["text"][:300], "source": c["source"],
             "score": c.get("rerank_score", c.get("score", 0)),
             "method": c.get("method", body.strategy)}
            for c in chunks
        ],
        "strategy": body.strategy,
        "reranked": body.rerank,
        **extra_info,
    }


@router.post("/rag/compare")
def compare_strategies(body: QueryInput):
    """Run all strategies on the same question and return side-by-side results."""
    results = {}
    for strategy in ["hybrid", "hyde", "multi_query"]:
        try:
            modified = QueryInput(question=body.question, strategy=strategy, rerank=True)
            results[strategy] = rag_query(modified)
        except Exception as e:
            results[strategy] = {"error": str(e)}
    return {"question": body.question, "comparison": results}


@router.get("/rag/stats")
def stats():
    return get_stats()
