import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_agent_run_service_unavailable():
    with patch("app.core.service.run_agent", new_callable=AsyncMock) as mock_run:
        import httpx
        mock_run.side_effect = httpx.ConnectError("unreachable")
        response = client.post("/api/v1/agent/run", json={
            "session_id": "test-session",
            "message": "hello",
        })
        assert response.status_code == 503
