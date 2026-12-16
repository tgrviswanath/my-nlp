"""Chroma-backed store tests (no Ollama)."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "rag-service"))


def test_chroma_add_and_dense_search(tmp_path, monkeypatch):
    from app.core import store
    from app.core import config

    monkeypatch.setattr(config.settings, "INDEX_DIR", str(tmp_path / "indexes"))
    monkeypatch.setattr(config.settings, "VECTOR_BACKEND", "chroma")
    monkeypatch.setattr(config.settings, "CHROMA_COLLECTION", "test_rag")
    monkeypatch.setattr(config.settings, "EMBED_MODEL", "all-MiniLM-L6-v2")

    # Reset module globals between runs
    store._loaded = False
    store._chunks = []
    store._bm25_corpus = []
    store._chroma_client = None
    store._chroma_collection = None
    store._model = None

    out = store.add_document(
        "Paris is the capital of France. The Louvre museum is in Paris France.",
        source="france.txt",
        chunk_size=20,
        overlap=5,
    )
    assert out["chunks_added"] >= 1
    assert out["vector_backend"] == "chroma"
    assert out["persisted"] is True

    hits = store.dense_search("capital of France", top_k=3)
    assert hits
    assert any("Paris" in h["text"] or "France" in h["text"] for h in hits)
    assert hits[0]["method"] == "dense_chroma"

    # BM25 corpus is kept in sync for hybrid search
    assert len(store._bm25_corpus) == out["total_chunks"]
    bm25 = store.bm25_search("Paris France Louvre", top_k=3)
    assert isinstance(bm25, list)

    stats = store.get_stats()
    assert stats["vector_backend"] == "chroma"
    assert stats["index_ready"] is True
    assert stats["chroma_path"]
