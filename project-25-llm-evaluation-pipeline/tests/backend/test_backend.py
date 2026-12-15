from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_eval_run_service_unavailable():
    with patch("app.api.routes.run_evaluation", new_callable=AsyncMock) as mock_run:
        import httpx
        mock_run.side_effect = httpx.ConnectError("unreachable")
        response = client.post("/api/v1/eval/run", json={
            "question": "q",
            "answer": "a",
            "context": ["c"],
        })
        assert response.status_code == 503


def test_prompt_loop_run_proxied():
    payload = {
        "experiment_id": "abc12345",
        "label": "v1",
        "aggregate_scores": {"ragas_overall": 0.8},
        "samples": [],
    }
    with patch("app.api.routes.run_prompt_loop", new_callable=AsyncMock, return_value=payload):
        response = client.post("/api/v1/eval/prompt-loop/run", json={
            "prompt_template": "Answer: {question}",
            "label": "v1",
        })
        assert response.status_code == 200
        assert response.json()["experiment_id"] == "abc12345"


def test_prompt_loop_compare_proxied():
    payload = {
        "recommendation": "Prefer experiment B (strict)",
        "deltas": {"ragas_overall": {"delta": 0.2, "direction": "improved"}},
        "summary": {"improved": 1, "regressed": 0, "stable": 0},
    }
    with patch("app.api.routes.compare_experiments", new_callable=AsyncMock, return_value=payload):
        response = client.post("/api/v1/eval/prompt-loop/compare", json={
            "experiment_id_a": "a",
            "experiment_id_b": "b",
        })
        assert response.status_code == 200
        assert "Prefer experiment B" in response.json()["recommendation"]
