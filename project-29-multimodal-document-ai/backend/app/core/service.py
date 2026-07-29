import httpx
from app.core.config import settings

NLP = settings.NLP_SERVICE_URL


async def upload(file_bytes: bytes, filename: str) -> dict:
    async with httpx.AsyncClient(timeout=120.0) as c:
        r = await c.post(f"{NLP}/api/v1/multimodal/upload",
                         files={"file": (filename, file_bytes)})
        r.raise_for_status()
        return r.json()


async def ask(question: str) -> dict:
    async with httpx.AsyncClient(timeout=60.0) as c:
        r = await c.post(f"{NLP}/api/v1/multimodal/ask", json={"question": question})
        r.raise_for_status()
        return r.json()


async def get_stats() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/multimodal/stats")
        r.raise_for_status()
        return r.json()
