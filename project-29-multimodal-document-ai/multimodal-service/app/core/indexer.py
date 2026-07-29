"""Embed and index text + image descriptions into FAISS."""
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from app.core.config import settings

_model = None
_index = None
_chunks: list[dict] = []


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBED_MODEL)
    return _model


def add_chunks(texts: list[str], source: str, page: int, chunk_type: str = "text"):
    global _index, _chunks
    model = _get_model()
    vecs = model.encode(texts).astype(np.float32)
    faiss.normalize_L2(vecs)
    if _index is None:
        _index = faiss.IndexFlatIP(vecs.shape[1])
    _index.add(vecs)
    for t in texts:
        _chunks.append({"text": t, "source": source, "page": page, "type": chunk_type})


def search(query: str, top_k: int = None) -> list[dict]:
    if _index is None or _index.ntotal == 0:
        return []
    k = top_k or settings.TOP_K
    model = _get_model()
    q = model.encode([query]).astype(np.float32)
    faiss.normalize_L2(q)
    scores, ids = _index.search(q, k)
    return [{"score": float(scores[0][i]), **_chunks[ids[0][i]]}
            for i in range(k) if ids[0][i] >= 0]


def stats() -> dict:
    return {"total_chunks": _index.ntotal if _index else 0,
            "documents": len({c["source"] for c in _chunks})}
