import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch
from backend.app.main import app


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        r = await c.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_ask_no_docs():
    with patch("backend.app.core.service.ask", new_callable=AsyncMock) as m:
        m.return_value = {"answer": "No documents loaded.", "sources": []}
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            r = await c.post("/api/v1/ask", json={"question": "What is this?"})
    assert r.status_code == 200
