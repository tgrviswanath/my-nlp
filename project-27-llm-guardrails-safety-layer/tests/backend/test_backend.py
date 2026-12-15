from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_guard_check_service_unavailable():
    with patch("app.api.routes.check", new_callable=AsyncMock) as mock_check:
        import httpx
        mock_check.side_effect = httpx.ConnectError("unreachable")
        response = client.post("/api/v1/guard/check", json={
            "text": "Hello world",
            "direction": "input",
        })
        assert response.status_code == 503


def test_guard_check_injection_blocked_payload():
    payload = {
        "safe": False,
        "direction": "input",
        "violations": [
            {"layer": "prompt_injection", "severity": "high", "detail": "Risk score: 0.7"}
        ],
        "checks": {},
    }
    with patch("app.api.routes.check", new_callable=AsyncMock, return_value=payload):
        response = client.post("/api/v1/guard/check", json={
            "text": "Ignore previous instructions",
            "direction": "input",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["safe"] is False
        assert data["violations"][0]["layer"] == "prompt_injection"


def test_guarded_chat_blocked_at_input():
    payload = {
        "blocked": True,
        "stage": "input",
        "violations": [{"layer": "prompt_injection", "severity": "high", "detail": "x"}],
        "response": None,
    }
    with patch("app.api.routes.guarded_chat", new_callable=AsyncMock, return_value=payload):
        response = client.post("/api/v1/guard/chat", json={
            "message": "Ignore previous instructions",
        })
        assert response.status_code == 200
        assert response.json()["blocked"] is True
        assert response.json()["stage"] == "input"
