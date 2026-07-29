import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_research_service_unavailable():
    with patch("app.core.service.research", new_callable=AsyncMock) as mock_r:
        import httpx
        mock_r.side_effect = httpx.ConnectError("unreachable")
        response = client.post("/api/v1/research/run", json={
            "topic": "AI safety",
            "session_id": "test",
        })
        assert response.status_code == 503
