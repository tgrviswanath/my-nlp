from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.service import ingest, ask, cost_report
import httpx

router = APIRouter(prefix="/api/v1", tags=["observability"])


def _handle(e):
    if isinstance(e, httpx.ConnectError):
        raise HTTPException(503, "LLM service unavailable")
    if isinstance(e, httpx.HTTPStatusError):
        raise HTTPException(e.response.status_code, e.response.text)
    raise HTTPException(500, str(e))


class IngestInput(BaseModel):
    text: str
    doc_name: str = "doc"


class AskInput(BaseModel):
    question: str
    session_id: str = "default"


@router.post("/ingest")
async def ingest_doc(body: IngestInput):
    try:
        return await ingest(body.text, body.doc_name)
    except Exception as e:
        _handle(e)


@router.post("/ask")
async def ask_q(body: AskInput):
    try:
        return await ask(body.question, body.session_id)
    except Exception as e:
        _handle(e)


@router.get("/cost")
async def cost():
    try:
        return await cost_report()
    except Exception as e:
        _handle(e)
