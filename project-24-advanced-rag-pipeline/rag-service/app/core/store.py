"""
Shared document store — FAISS index + BM25 corpus + chunk metadata.

Persists to disk under INDEX_DIR so indexes survive process restarts.
All retrieval modules (hybrid_search, hyde, multi_query) share this store.
"""
from __future__ import annotations

import json
import pickle
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app.core.config import settings

_model: SentenceTransformer | None = None
_index: faiss.Index | None = None
_chunks: list[dict] = []  # {text, source}
_bm25_corpus: list[list[str]] = []  # tokenized chunks for BM25
_loaded = False


def _index_dir() -> Path:
    path = Path(settings.INDEX_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _paths() -> dict[str, Path]:
    base = _index_dir()
    return {
        "faiss": base / "faiss.index",
        "chunks": base / "chunks.pkl",
        "bm25": base / "bm25.pkl",
        "meta": base / "meta.json",
    }


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBED_MODEL)
    return _model


def _tokenize(text: str) -> list[str]:
    return text.lower().split()


def _save() -> None:
    """Persist FAISS + chunk metadata + BM25 corpus to disk."""
    paths = _paths()
    if _index is not None and _index.ntotal > 0:
        faiss.write_index(_index, str(paths["faiss"]))
    with open(paths["chunks"], "wb") as f:
        pickle.dump(_chunks, f)
    with open(paths["bm25"], "wb") as f:
        pickle.dump(_bm25_corpus, f)
    with open(paths["meta"], "w", encoding="utf-8") as f:
        json.dump(
            {
                "total_chunks": len(_chunks),
                "total_docs": len({c["source"] for c in _chunks}),
                "embed_model": settings.EMBED_MODEL,
                "persisted": True,
            },
            f,
            indent=2,
        )


def _load() -> None:
    """Load persisted index if present. Safe to call multiple times."""
    global _index, _chunks, _bm25_corpus, _loaded
    if _loaded:
        return
    _loaded = True

    paths = _paths()
    if not paths["faiss"].exists() or not paths["chunks"].exists():
        return

    try:
        _index = faiss.read_index(str(paths["faiss"]))
        with open(paths["chunks"], "rb") as f:
            _chunks = pickle.load(f)
        if paths["bm25"].exists():
            with open(paths["bm25"], "rb") as f:
                _bm25_corpus = pickle.load(f)
        else:
            _bm25_corpus = [_tokenize(c["text"]) for c in _chunks]
    except Exception:
        # Corrupt index — start fresh rather than crash the service
        _index = None
        _chunks = []
        _bm25_corpus = []


def ensure_loaded() -> None:
    _load()


def add_document(
    text: str, source: str = "doc", chunk_size: int = 300, overlap: int = 50
) -> dict:
    """Chunk, embed, index, and persist a document."""
    global _index, _chunks, _bm25_corpus
    ensure_loaded()

    words = text.split()
    raw_chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i : i + chunk_size])
        raw_chunks.append(chunk)
        i += chunk_size - overlap

    if not raw_chunks:
        return {"chunks_added": 0, "total_chunks": len(_chunks), "persisted": True}

    model = _get_model()
    vecs = model.encode(raw_chunks).astype(np.float32)
    faiss.normalize_L2(vecs)

    if _index is None:
        _index = faiss.IndexFlatIP(vecs.shape[1])

    _index.add(vecs)
    for chunk in raw_chunks:
        _chunks.append({"text": chunk, "source": source})
        _bm25_corpus.append(_tokenize(chunk))

    _save()
    return {
        "chunks_added": len(raw_chunks),
        "total_chunks": len(_chunks),
        "persisted": True,
        "index_dir": str(_index_dir()),
    }


def dense_search(query: str, top_k: int = None) -> list[dict]:
    """FAISS cosine similarity search."""
    ensure_loaded()
    if _index is None or _index.ntotal == 0:
        return []
    k = top_k or settings.TOP_K
    model = _get_model()
    q_vec = model.encode([query]).astype(np.float32)
    faiss.normalize_L2(q_vec)
    scores, ids = _index.search(q_vec, min(k, _index.ntotal))
    return [
        {
            "text": _chunks[i]["text"],
            "source": _chunks[i]["source"],
            "score": float(s),
            "method": "dense",
        }
        for s, i in zip(scores[0], ids[0])
        if i >= 0
    ]


def bm25_search(query: str, top_k: int = None) -> list[dict]:
    """BM25 keyword search."""
    ensure_loaded()
    if not _bm25_corpus:
        return []
    from rank_bm25 import BM25Okapi

    k = top_k or settings.TOP_K
    bm25 = BM25Okapi(_bm25_corpus)
    scores = bm25.get_scores(_tokenize(query))
    top_ids = np.argsort(scores)[::-1][:k]
    return [
        {
            "text": _chunks[i]["text"],
            "source": _chunks[i]["source"],
            "score": float(scores[i]),
            "method": "bm25",
        }
        for i in top_ids
        if scores[i] > 0
    ]


def get_stats() -> dict:
    ensure_loaded()
    paths = _paths()
    return {
        "total_chunks": len(_chunks),
        "total_docs": len({c["source"] for c in _chunks}),
        "index_ready": _index is not None and _index.ntotal > 0,
        "persisted": paths["faiss"].exists(),
        "index_dir": str(_index_dir()),
        "embed_model": settings.EMBED_MODEL,
    }
