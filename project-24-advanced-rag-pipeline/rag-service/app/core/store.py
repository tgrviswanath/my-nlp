"""
Shared document store — Chroma (dense) + BM25 corpus.

VECTOR_BACKEND=chroma (default): PersistentClient under INDEX_DIR/chroma
VECTOR_BACKEND=faiss: legacy FAISS files (optional fallback)

All retrieval modules (hybrid_search, hyde, multi_query) share this store.
"""
from __future__ import annotations

import json
import pickle
import uuid
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from app.core.config import settings

_model: SentenceTransformer | None = None
_chunks: list[dict] = []  # {text, source, id?}
_bm25_corpus: list[list[str]] = []
_loaded = False

# Chroma
_chroma_client = None
_chroma_collection = None

# Optional FAISS fallback
_faiss_index = None


def _index_dir() -> Path:
    path = Path(settings.INDEX_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _chroma_dir() -> Path:
    path = _index_dir() / "chroma"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _bm25_paths() -> dict[str, Path]:
    base = _index_dir()
    return {
        "chunks": base / "chunks.pkl",
        "bm25": base / "bm25.pkl",
        "meta": base / "meta.json",
        "faiss": base / "faiss.index",
    }


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBED_MODEL)
    return _model


def _tokenize(text: str) -> list[str]:
    return text.lower().split()


def _backend() -> str:
    return (settings.VECTOR_BACKEND or "chroma").lower().strip()


def _get_chroma_collection():
    global _chroma_client, _chroma_collection
    if _chroma_collection is not None:
        return _chroma_collection

    import chromadb
    from chromadb.config import Settings as ChromaSettings

    _chroma_client = chromadb.PersistentClient(
        path=str(_chroma_dir()),
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    _chroma_collection = _chroma_client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION,
        metadata={"hnsw:space": "cosine", "embed_model": settings.EMBED_MODEL},
    )
    return _chroma_collection


def _save_bm25_side() -> None:
    """Persist BM25/chunk side files (Chroma holds dense vectors)."""
    paths = _bm25_paths()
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
                "vector_backend": _backend(),
                "persisted": True,
                "chroma_path": str(_chroma_dir()) if _backend() == "chroma" else None,
            },
            f,
            indent=2,
        )


def _rebuild_bm25_from_chunks() -> None:
    global _bm25_corpus
    _bm25_corpus = [_tokenize(c["text"]) for c in _chunks]


def _load_chroma() -> None:
    global _chunks, _bm25_corpus
    collection = _get_chroma_collection()
    count = collection.count()
    if count == 0:
        # Try BM25 side files only
        paths = _bm25_paths()
        if paths["chunks"].exists():
            with open(paths["chunks"], "rb") as f:
                _chunks = pickle.load(f)
            if paths["bm25"].exists():
                with open(paths["bm25"], "rb") as f:
                    _bm25_corpus = pickle.load(f)
            else:
                _rebuild_bm25_from_chunks()
        return

    data = collection.get(include=["documents", "metadatas"])
    ids = data.get("ids") or []
    docs = data.get("documents") or []
    metas = data.get("metadatas") or []
    _chunks = []
    for i, doc_id in enumerate(ids):
        meta = metas[i] if i < len(metas) and metas[i] else {}
        _chunks.append(
            {
                "id": doc_id,
                "text": docs[i] if i < len(docs) else "",
                "source": meta.get("source", "doc"),
            }
        )
    paths = _bm25_paths()
    if paths["bm25"].exists() and len(_chunks) > 0:
        with open(paths["bm25"], "rb") as f:
            loaded_bm25 = pickle.load(f)
        if len(loaded_bm25) == len(_chunks):
            _bm25_corpus = loaded_bm25
            return
    _rebuild_bm25_from_chunks()


def _load_faiss() -> None:
    global _faiss_index, _chunks, _bm25_corpus
    import faiss

    paths = _bm25_paths()
    if not paths["faiss"].exists() or not paths["chunks"].exists():
        return
    try:
        _faiss_index = faiss.read_index(str(paths["faiss"]))
        with open(paths["chunks"], "rb") as f:
            _chunks = pickle.load(f)
        if paths["bm25"].exists():
            with open(paths["bm25"], "rb") as f:
                _bm25_corpus = pickle.load(f)
        else:
            _rebuild_bm25_from_chunks()
    except Exception:
        _faiss_index = None
        _chunks = []
        _bm25_corpus = []


def _load() -> None:
    global _loaded
    if _loaded:
        return
    _loaded = True
    if _backend() == "faiss":
        _load_faiss()
    else:
        _load_chroma()


def ensure_loaded() -> None:
    _load()


def add_document(
    text: str, source: str = "doc", chunk_size: int = 300, overlap: int = 50
) -> dict:
    """Chunk, embed, index (Chroma or FAISS), and persist."""
    global _chunks, _bm25_corpus, _faiss_index
    ensure_loaded()

    words = text.split()
    raw_chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i : i + chunk_size])
        raw_chunks.append(chunk)
        i += chunk_size - overlap

    if not raw_chunks:
        return {
            "chunks_added": 0,
            "total_chunks": len(_chunks),
            "persisted": True,
            "vector_backend": _backend(),
        }

    model = _get_model()
    vecs = model.encode(raw_chunks).astype(np.float32)

    if _backend() == "chroma":
        # Chroma cosine space: normalize embeddings
        norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-12
        vecs = vecs / norms
        collection = _get_chroma_collection()
        ids = [str(uuid.uuid4()) for _ in raw_chunks]
        collection.add(
            ids=ids,
            documents=raw_chunks,
            embeddings=vecs.tolist(),
            metadatas=[{"source": source} for _ in raw_chunks],
        )
        for doc_id, chunk in zip(ids, raw_chunks):
            _chunks.append({"id": doc_id, "text": chunk, "source": source})
            _bm25_corpus.append(_tokenize(chunk))
        _save_bm25_side()
    else:
        import faiss

        faiss.normalize_L2(vecs)
        if _faiss_index is None:
            _faiss_index = faiss.IndexFlatIP(vecs.shape[1])
        _faiss_index.add(vecs)
        for chunk in raw_chunks:
            _chunks.append({"text": chunk, "source": source})
            _bm25_corpus.append(_tokenize(chunk))
        paths = _bm25_paths()
        faiss.write_index(_faiss_index, str(paths["faiss"]))
        _save_bm25_side()

    return {
        "chunks_added": len(raw_chunks),
        "total_chunks": len(_chunks),
        "persisted": True,
        "vector_backend": _backend(),
        "index_dir": str(_index_dir()),
    }


def dense_search(query: str, top_k: int = None) -> list[dict]:
    """Dense similarity search via Chroma (default) or FAISS."""
    ensure_loaded()
    k = top_k or settings.TOP_K
    if not _chunks:
        return []

    model = _get_model()
    q_vec = model.encode([query]).astype(np.float32)

    if _backend() == "chroma":
        collection = _get_chroma_collection()
        if collection.count() == 0:
            return []
        norms = np.linalg.norm(q_vec, axis=1, keepdims=True) + 1e-12
        q_vec = q_vec / norms
        result = collection.query(
            query_embeddings=q_vec.tolist(),
            n_results=min(k, collection.count()),
            include=["documents", "metadatas", "distances"],
        )
        docs = (result.get("documents") or [[]])[0]
        metas = (result.get("metadatas") or [[]])[0]
        dists = (result.get("distances") or [[]])[0]
        out = []
        for doc, meta, dist in zip(docs, metas, dists):
            # cosine distance → similarity-like score
            score = 1.0 - float(dist) if dist is not None else 0.0
            out.append(
                {
                    "text": doc,
                    "source": (meta or {}).get("source", "doc"),
                    "score": score,
                    "method": "dense_chroma",
                }
            )
        return out

    # FAISS
    import faiss

    if _faiss_index is None or _faiss_index.ntotal == 0:
        return []
    faiss.normalize_L2(q_vec)
    scores, ids = _faiss_index.search(q_vec, min(k, _faiss_index.ntotal))
    return [
        {
            "text": _chunks[i]["text"],
            "source": _chunks[i]["source"],
            "score": float(s),
            "method": "dense_faiss",
        }
        for s, i in zip(scores[0], ids[0])
        if i >= 0
    ]


def bm25_search(query: str, top_k: int = None) -> list[dict]:
    """BM25 keyword search over the same chunk corpus."""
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
    backend = _backend()
    chroma_count = 0
    if backend == "chroma":
        try:
            chroma_count = _get_chroma_collection().count()
        except Exception:
            chroma_count = 0

    index_ready = len(_chunks) > 0 or chroma_count > 0
    if backend == "faiss":
        index_ready = _faiss_index is not None and _faiss_index.ntotal > 0

    return {
        "total_chunks": len(_chunks) or chroma_count,
        "total_docs": len({c["source"] for c in _chunks}) if _chunks else 0,
        "index_ready": index_ready,
        "persisted": True if index_ready else (_chroma_dir() / "..").exists(),
        "vector_backend": backend,
        "chroma_path": str(_chroma_dir()) if backend == "chroma" else None,
        "index_dir": str(_index_dir()),
        "embed_model": settings.EMBED_MODEL,
    }
