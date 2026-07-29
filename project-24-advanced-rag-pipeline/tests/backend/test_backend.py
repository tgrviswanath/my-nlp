import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_rag_query_service_unavailable():
    with patch("app.core.service.query_rag", new_callable=AsyncMock) as mock_q:
        import httpx
        mock_q.side_effect = httpx.ConnectError("unreachable")
        response = client.post("/api/v1/rag/query", json={
            "question": "What is RAG?",
            "strategy": "hybrid",
        })
        assert response.status_code == 503
