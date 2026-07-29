import httpx
from app.core.config import settings

NLP = settings.NLP_SERVICE_URL


async def check(text: str, direction: str = "input") -> dict:
    async with httpx.AsyncClient(timeout=60.0) as c:
        r = await c.post(f"{NLP}/api/v1/guard/check",
                         json={"text": text, "direction": direction})
        r.raise_for_status()
        return r.json()


async def guarded_chat(message: str) -> dict:
    async with httpx.AsyncClient(timeout=120.0) as c:
        r = await c.post(f"{NLP}/api/v1/guard/chat", json={"message": message})
        r.raise_for_status()
        return r.json()


async def get_violations() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/guard/violations")
        r.raise_for_status()
        return r.json()


async def get_topics() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/guard/topics")
        r.raise_for_status()
        return r.json()


async def update_topics(topics: list[str]) -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.post(f"{NLP}/api/v1/guard/topics", json={"topics": topics})
        r.raise_for_status()
        return r.json()
