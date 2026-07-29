import httpx
from app.core.config import settings

NLP = settings.NLP_SERVICE_URL


async def query_rag(question: str, strategy: str = "hybrid", do_rerank: bool = True) -> dict:
    async with httpx.AsyncClient(timeout=180.0) as c:
        r = await c.post(f"{NLP}/api/v1/rag/query",
                         json={"question": question, "strategy": strategy, "rerank": do_rerank})
        r.raise_for_status()
        return r.json()


async def compare_strategies(question: str) -> dict:
    async with httpx.AsyncClient(timeout=300.0) as c:
        r = await c.post(f"{NLP}/api/v1/rag/compare",
                         json={"question": question, "strategy": "hybrid"})
        r.raise_for_status()
        return r.json()


async def ingest(text: str, source: str = "doc") -> dict:
    async with httpx.AsyncClient(timeout=60.0) as c:
        r = await c.post(f"{NLP}/api/v1/rag/ingest",
                         json={"text": text, "source": source})
        r.raise_for_status()
        return r.json()


async def get_stats() -> dict:
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{NLP}/api/v1/rag/stats")
        r.raise_for_status()
        return r.json()
