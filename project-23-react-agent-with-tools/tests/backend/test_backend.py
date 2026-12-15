from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_service_unavailable():
    with patch("app.api.routes.chat", new_callable=AsyncMock) as mock_chat:
        import httpx
        mock_chat.side_effect = httpx.ConnectError("unreachable")
        response = client.post("/api/v1/chat", json={
            "session_id": "test-session",
            "message": "hello",
        })
        assert response.status_code == 503


def test_chat_ok_returns_steps():
    payload = {
        "session_id": "test-session",
        "answer": "65536",
        "steps": [
            {
                "thought": "use calculator",
                "tool": "calculator",
                "tool_input": "2**16",
                "tool_args": {"expression": "2**16"},
                "observation": "65536",
                "protocol": "json",
            }
        ],
        "iterations": 2,
    }
    with patch("app.api.routes.chat", new_callable=AsyncMock, return_value=payload):
        response = client.post("/api/v1/chat", json={
            "session_id": "test-session",
            "message": "What is 2**16?",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["answer"] == "65536"
        assert data["steps"][0]["tool"] == "calculator"


def test_tools_endpoint_ok():
    payload = {
        "tools": [{"name": "calculator", "description": "math", "parameters": {}}],
        "protocol": "json_tool_call",
    }
    with patch("app.api.routes.get_tools", new_callable=AsyncMock, return_value=payload):
        response = client.get("/api/v1/tools")
        assert response.status_code == 200
        assert response.json()["protocol"] == "json_tool_call"
