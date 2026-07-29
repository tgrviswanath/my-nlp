"""
Multi-Query Retrieval.

Generates N alternative phrasings of the question, runs retrieval
for each, then merges and deduplicates results. Higher recall than
single-query retrieval because different phrasings surface different chunks.
"""
import ollama
from app.core.store import dense_search
from app.core.config import settings


def expand_queries(question: str, n: int = 3) -> list[str]:
    """Ask the LLM to generate n alternative phrasings of the question."""
    prompt = (
        f"Generate {n} different ways to ask the following question. "
        f"Each version should use different wording but ask the same thing. "
        f"Output ONLY the questions, one per line, no numbering, no extra text.\n\n"
        f"Original question: {question}\n\nAlternative questions:"
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.7, "num_predict": 200},
        )
        lines = [l.strip() for l in resp["message"]["content"].strip().split("\n") if l.strip()]
        queries = [question] + lines[:n]   # always include original
        return list(dict.fromkeys(queries))  # deduplicate preserving order
    except Exception:
        return [question]


def multi_query_search(question: str, top_k: int = None) -> dict:
    """
    Retrieve using multiple query variants:
      1. Generate n alternative phrasings
      2. Run dense search for each
      3. Merge and deduplicate results (keep best score per chunk)
    """
    k = top_k or settings.TOP_K
    queries = expand_queries(question, n=3)

    seen_texts: dict[str, dict] = {}
    for q in queries:
        results = dense_search(q, top_k=k)
        for r in results:
            key = r["text"][:100]
            if key not in seen_texts or r["score"] > seen_texts[key]["score"]:
                seen_texts[key] = {**r, "method": "multi_query"}

    # Sort by score descending, take top_k
    merged = sorted(seen_texts.values(), key=lambda x: x["score"], reverse=True)[:k]

    return {
        "queries_used": queries,
        "results": merged,
    }
