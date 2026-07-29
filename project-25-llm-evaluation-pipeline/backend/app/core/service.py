import httpx
from app.core.config import settings

NLP_URL = settings.NLP_SERVICE_URL


async def run_evaluation(payload: dict) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{NLP_URL}/api/v1/eval/run",
            json=payload,
            timeout=180.0,
        )
        r.raise_for_status()
        return r.json()
