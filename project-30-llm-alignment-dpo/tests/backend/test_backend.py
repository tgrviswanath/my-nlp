from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_train_status_unavailable():
    with patch("app.api.routes.get_status", new_callable=AsyncMock) as mock_s:
        import httpx
        mock_s.side_effect = httpx.ConnectError("unreachable")
        response = client.get("/api/v1/train/status")
        assert response.status_code == 503


def test_feedback_proxied():
    payload = {
        "feedback": {"id": "x1", "rating": "up"},
        "pair_created": None,
    }
    with patch("app.api.routes.submit_feedback", new_callable=AsyncMock, return_value=payload):
        response = client.post("/api/v1/train/feedback", json={
            "prompt": "hi",
            "model": "sft_model",
            "response": "hello",
            "rating": "up",
        })
        assert response.status_code == 200
        assert response.json()["feedback"]["rating"] == "up"


def test_feedback_stats_proxied():
    payload = {"feedback_count": 2, "pairs_count": 1, "thumbs_up": 1, "thumbs_down": 1}
    with patch("app.api.routes.feedback_stats", new_callable=AsyncMock, return_value=payload):
        response = client.get("/api/v1/train/feedback/stats")
        assert response.status_code == 200
        assert response.json()["pairs_count"] == 1
