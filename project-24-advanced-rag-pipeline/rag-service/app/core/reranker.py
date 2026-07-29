"""
CrossEncoder Re-ranker.

After initial retrieval (any method), re-score each chunk against the
query using a CrossEncoder model. More accurate than bi-encoder similarity
because it looks at the query and document together.

Model: cross-encoder/ms-marco-MiniLM-L-6-v2 (~70MB, CPU-ok)
"""
from sentence_transformers import CrossEncoder
from app.core.config import settings

RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
_reranker: CrossEncoder | None = None


def _get_reranker() -> CrossEncoder:
    global _reranker
    if _reranker is None:
        _reranker = CrossEncoder(RERANK_MODEL)
    return _reranker


def rerank(query: str, docs: list[dict], top_k: int = None) -> list[dict]:
    """
    Re-score and re-rank retrieved docs using CrossEncoder.
    Returns top_k docs sorted by cross-encoder score.
    """
    if not docs:
        return []

    k = top_k or settings.TOP_K
    reranker = _get_reranker()

    pairs = [(query, doc["text"]) for doc in docs]
    scores = reranker.predict(pairs)

    reranked = []
    for doc, score in zip(docs, scores):
        reranked.append({**doc, "rerank_score": round(float(score), 4), "method": "reranked"})

    reranked.sort(key=lambda x: x["rerank_score"], reverse=True)
    return reranked[:k]
