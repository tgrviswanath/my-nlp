from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.service import research
import httpx

router = APIRouter(prefix="/api/v1", tags=["research"])


class ResearchInput(BaseModel):
    topic: str
    session_id: str = "default"


def _handle(e: Exception):
    if isinstance(e, httpx.ConnectError):
        raise HTTPException(status_code=503, detail="Agent service unavailable")
    if isinstance(e, httpx.HTTPStatusError):
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    raise HTTPException(status_code=500, detail=str(e))


@router.post("/research/run")
async def research_run(body: ResearchInput):
    try:
        return await research(body.topic, body.session_id)
    except Exception as e:
        _handle(e)
