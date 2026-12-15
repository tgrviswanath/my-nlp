import httpx
from app.core.config import settings

NLP = settings.NLP_SERVICE_URL


async def start_sft() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.post(f"{NLP}/api/v1/train/sft")
        r.raise_for_status()
        return r.json()


async def start_dpo() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.post(f"{NLP}/api/v1/train/dpo")
        r.raise_for_status()
        return r.json()


async def get_status() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/train/status")
        r.raise_for_status()
        return r.json()


async def compare(prompt: str) -> dict:
    async with httpx.AsyncClient(timeout=180.0) as c:
        r = await c.post(f"{NLP}/api/v1/train/compare", json={"prompt": prompt})
        r.raise_for_status()
        return r.json()


async def submit_feedback(payload: dict) -> dict:
    async with httpx.AsyncClient(timeout=30.0) as c:
        r = await c.post(f"{NLP}/api/v1/train/feedback", json=payload)
        r.raise_for_status()
        return r.json()


async def feedback_stats() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/train/feedback/stats")
        r.raise_for_status()
        return r.json()


async def list_pairs() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/train/feedback/pairs")
        r.raise_for_status()
        return r.json()
