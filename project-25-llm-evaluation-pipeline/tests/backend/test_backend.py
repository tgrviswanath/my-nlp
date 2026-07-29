import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_eval_run_service_unavailable():
    with patch("app.core.service.run_evaluation", new_callable=AsyncMock) as mock_eval:
        import httpx
        mock_eval.side_effect = httpx.ConnectError("unreachable")
        response = client.post("/api/v1/eval/run", json={
            "question": "What is RAG?",
            "answer": "RAG is Retrieval Augmented Generation.",
            "context": ["RAG combines retrieval with generation."],
            "ground_truth": "",
        })
        assert response.status_code == 503
