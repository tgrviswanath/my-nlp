import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_guard_check_service_unavailable():
    with patch("app.core.service.check_input", new_callable=AsyncMock) as mock_check:
        import httpx
        mock_check.side_effect = httpx.ConnectError("unreachable")
        response = client.post("/api/v1/guard/check", json={
            "text": "Hello world",
            "direction": "input",
        })
        assert response.status_code == 503
