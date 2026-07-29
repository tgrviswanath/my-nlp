"""
Shared document store — FAISS index + BM25 corpus + chunk metadata.
All retrieval modules (hybrid_search, hyde, multi_query) share this store.
"""
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from app.core.config import settings

_model: SentenceTransformer | None = None
_index: faiss.Index | None = None
_chunks: list[dict] = []   # {text, source, doc_id}
_bm25_corpus: list[list[str]] = []  # tokenized chunks for BM25


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBED_MODEL)
    return _model


def _tokenize(text: str) -> list[str]:
    return text.lower().split()


def add_document(text: str, source: str = "doc", chunk_size: int = 300, overlap: int = 50) -> dict:
    """Chunk, embed, and index a document."""
    global _index, _chunks, _bm25_corpus

    words = text.split()
    raw_chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i: i + chunk_size])
        raw_chunks.append(chunk)
        i += chunk_size - overlap

    if not raw_chunks:
        return {"chunks_added": 0}

    model = _get_model()
    vecs = model.encode(raw_chunks).astype(np.float32)
    faiss.normalize_L2(vecs)

    if _index is None:
        _index = faiss.IndexFlatIP(vecs.shape[1])

    _index.add(vecs)
    for chunk in raw_chunks:
        _chunks.append({"text": chunk, "source": source})
        _bm25_corpus.append(_tokenize(chunk))

    return {"chunks_added": len(raw_chunks), "total_chunks": len(_chunks)}


def dense_search(query: str, top_k: int = None) -> list[dict]:
    """FAISS cosine similarity search."""
    if _index is None or _index.ntotal == 0:
        return []
    k = top_k or settings.TOP_K
    model = _get_model()
    q_vec = model.encode([query]).astype(np.float32)
    faiss.normalize_L2(q_vec)
    scores, ids = _index.search(q_vec, min(k, _index.ntotal))
    return [
        {"text": _chunks[i]["text"], "source": _chunks[i]["source"], "score": float(s), "method": "dense"}
        for s, i in zip(scores[0], ids[0]) if i >= 0
    ]


def bm25_search(query: str, top_k: int = None) -> list[dict]:
    """BM25 keyword search."""
    if not _bm25_corpus:
        return []
    from rank_bm25 import BM25Okapi
    k = top_k or settings.TOP_K
    bm25 = BM25Okapi(_bm25_corpus)
    scores = bm25.get_scores(_tokenize(query))
    top_ids = np.argsort(scores)[::-1][:k]
    return [
        {"text": _chunks[i]["text"], "source": _chunks[i]["source"],
         "score": float(scores[i]), "method": "bm25"}
        for i in top_ids if scores[i] > 0
    ]


def get_stats() -> dict:
    return {
        "total_chunks": len(_chunks),
        "total_docs": len({c["source"] for c in _chunks}),
        "index_ready": _index is not None,
        "embed_model": settings.EMBED_MODEL,
    }
