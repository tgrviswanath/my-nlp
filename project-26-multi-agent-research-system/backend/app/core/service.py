import httpx
from app.core.config import settings

NLP_URL = settings.NLP_SERVICE_URL


async def research(topic: str, session_id: str) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{NLP_URL}/api/v1/research/run",
            json={"topic": topic, "session_id": session_id},
            timeout=300.0,
        )
        r.raise_for_status()
        return r.json()
