"""
FAISS-backed knowledge base.
Documents are chunked, embedded with sentence-transformers, and stored in FAISS.
Supports adding documents at runtime and semantic similarity search.
"""
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from app.core.config import settings

_model: SentenceTransformer | None = None
_index: faiss.Index | None = None
_chunks: list[dict] = []  # [{text, source}]


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBED_MODEL)
    return _model


def _chunk_text(text: str, chunk_size: int = 400, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks."""
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks


def add_document(text: str, source: str = "user") -> dict:
    """Chunk, embed and add a document to the FAISS index."""
    global _index, _chunks
    model = _get_model()
    chunks = _chunk_text(text)
    if not chunks:
        return {"chunks_added": 0}

    vecs = model.encode(chunks).astype(np.float32)
    faiss.normalize_L2(vecs)

    if _index is None:
        _index = faiss.IndexFlatIP(vecs.shape[1])

    _index.add(vecs)
    for chunk in chunks:
        _chunks.append({"text": chunk, "source": source})

    return {"chunks_added": len(chunks), "total_chunks": len(_chunks)}


def search(query: str, top_k: int = 3) -> list[dict]:
    """Search for top-k relevant chunks using cosine similarity."""
    if _index is None or _index.ntotal == 0:
        return []
    model = _get_model()
    q_vec = model.encode([query]).astype(np.float32)
    faiss.normalize_L2(q_vec)
    scores, ids = _index.search(q_vec, min(top_k, _index.ntotal))
    results = []
    for score, idx in zip(scores[0], ids[0]):
        if idx >= 0:
            results.append({
                "text": _chunks[idx]["text"],
                "source": _chunks[idx]["source"],
                "score": float(score),
            })
    return results


def get_stats() -> dict:
    return {
        "total_chunks": len(_chunks),
        "total_docs": len({c["source"] for c in _chunks}),
        "index_ready": _index is not None,
    }
