"""
Hybrid Search: Dense (Chroma/FAISS) + Sparse (BM25) with Reciprocal Rank Fusion (RRF).

RRF score = sum(1 / (k + rank_i)) for each retrieval method.
Default k=60 is the standard RRF constant that works well in practice.
"""
from app.core.store import dense_search, bm25_search
from app.core.config import settings


def _rrf_fuse(dense_results: list[dict], bm25_results: list[dict], k: int = 60) -> list[dict]:
    """Merge two ranked lists using Reciprocal Rank Fusion."""
    scores: dict[str, float] = {}
    texts: dict[str, dict] = {}

    for rank, doc in enumerate(dense_results):
        key = doc["text"][:100]  # dedup key
        scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank + 1)
        texts[key] = doc

    for rank, doc in enumerate(bm25_results):
        key = doc["text"][:100]
        scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank + 1)
        if key not in texts:
            texts[key] = doc

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    result = []
    for key, rrf_score in ranked:
        doc = dict(texts[key])
        doc["score"] = round(rrf_score, 4)
        doc["method"] = "hybrid_rrf"
        result.append(doc)
    return result


def hybrid_search(query: str, top_k: int = None) -> list[dict]:
    """
    Retrieve using dense (Chroma by default) + BM25 (sparse),
    then fuse rankings with RRF and return top_k results.
    """
    k = top_k or settings.TOP_K
    dense = dense_search(query, top_k=k * 2)
    bm25 = bm25_search(query, top_k=k * 2)

    if not dense and not bm25:
        return []

    fused = _rrf_fuse(dense, bm25)
    return fused[:k]
