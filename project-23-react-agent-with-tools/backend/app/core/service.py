import httpx
from app.core.config import settings

NLP = settings.NLP_SERVICE_URL


async def chat(message: str, session_id: str = "default") -> dict:
    async with httpx.AsyncClient(timeout=180.0) as c:
        r = await c.post(f"{NLP}/api/v1/agent/chat",
                         json={"message": message, "session_id": session_id})
        r.raise_for_status()
        return r.json()


async def add_doc(text: str, source: str = "user") -> dict:
    async with httpx.AsyncClient(timeout=60.0) as c:
        r = await c.post(f"{NLP}/api/v1/agent/docs",
                         json={"text": text, "source": source})
        r.raise_for_status()
        return r.json()


async def get_tools() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/agent/tools")
        r.raise_for_status()
        return r.json()


async def get_stats() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/agent/stats")
        r.raise_for_status()
        return r.json()
