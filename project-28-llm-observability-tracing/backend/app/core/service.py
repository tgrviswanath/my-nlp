import httpx
from app.core.config import settings

NLP = settings.NLP_SERVICE_URL


async def ingest(text: str, doc_name: str) -> dict:
    async with httpx.AsyncClient(timeout=60.0) as c:
        r = await c.post(f"{NLP}/api/v1/llm/ingest",
                         json={"text": text, "doc_name": doc_name})
        r.raise_for_status()
        return r.json()


async def ask(question: str, session_id: str) -> dict:
    async with httpx.AsyncClient(timeout=120.0) as c:
        r = await c.post(f"{NLP}/api/v1/llm/ask",
                         json={"question": question, "session_id": session_id})
        r.raise_for_status()
        return r.json()


async def cost_report() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/llm/cost")
        r.raise_for_status()
        return r.json()
