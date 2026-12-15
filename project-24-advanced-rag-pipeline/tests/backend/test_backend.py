from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)
API_KEY = "dev-rag-key"
AUTH = {"X-API-Key": API_KEY}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_rag_query_requires_api_key():
    response = client.post("/api/v1/rag/query", json={
        "question": "What is RAG?",
        "strategy": "hybrid",
    })
    assert response.status_code == 401


def test_rag_query_rejects_bad_api_key():
    response = client.post(
        "/api/v1/rag/query",
        json={"question": "What is RAG?", "strategy": "hybrid"},
        headers={"X-API-Key": "wrong-key"},
    )
    assert response.status_code == 401


def test_rag_query_service_unavailable():
    with patch("app.api.routes.query_rag", new_callable=AsyncMock) as mock_q:
        import httpx
        mock_q.side_effect = httpx.ConnectError("unreachable")
        response = client.post(
            "/api/v1/rag/query",
            json={"question": "What is RAG?", "strategy": "hybrid"},
            headers=AUTH,
        )
        assert response.status_code == 503


def test_rag_query_ok():
    payload = {
        "question": "What is RAG?",
        "answer": "Retrieval Augmented Generation",
        "sources": [],
        "strategy": "hybrid",
    }
    with patch("app.api.routes.query_rag", new_callable=AsyncMock, return_value=payload):
        response = client.post(
            "/api/v1/rag/query",
            json={"question": "What is RAG?", "strategy": "hybrid"},
            headers=AUTH,
        )
        assert response.status_code == 200
        assert response.json()["answer"] == "Retrieval Augmented Generation"


def test_rag_ingest_ok():
    payload = {"chunks_added": 2, "total_chunks": 2, "persisted": True}
    with patch("app.api.routes.ingest", new_callable=AsyncMock, return_value=payload):
        response = client.post(
            "/api/v1/rag/ingest",
            json={"text": "hello world " * 50, "source": "doc"},
            headers=AUTH,
        )
        assert response.status_code == 200
        assert response.json()["persisted"] is True


def test_rag_stats_ok():
    payload = {
        "total_chunks": 3,
        "total_docs": 1,
        "index_ready": True,
        "persisted": True,
    }
    with patch("app.api.routes.get_stats", new_callable=AsyncMock, return_value=payload):
        response = client.get("/api/v1/rag/stats", headers=AUTH)
        assert response.status_code == 200
        assert response.json()["persisted"] is True


def test_rag_stream_endpoint_wires_up():
    async def fake_stream(*_args, **_kwargs):
        yield b"event: meta\ndata: {\"strategy\":\"hybrid\",\"sources\":[]}\n\n"
        yield b"event: token\ndata: \"Hello\"\n\n"
        yield b"event: done\ndata: {}\n\n"

    with patch("app.api.routes.stream_rag", side_effect=fake_stream):
        response = client.post(
            "/api/v1/rag/query/stream",
            json={"question": "hi", "strategy": "hybrid"},
            headers=AUTH,
        )
        assert response.status_code == 200
        assert "text/event-stream" in response.headers.get("content-type", "")
        body = response.text
        assert "event: meta" in body
        assert "Hello" in body
        assert "event: done" in body
