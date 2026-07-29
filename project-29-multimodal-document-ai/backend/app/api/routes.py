from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.core.service import upload, ask, get_stats
import httpx

router = APIRouter(prefix="/api/v1", tags=["multimodal"])


def _handle(e):
    if isinstance(e, httpx.ConnectError):
        raise HTTPException(503, "Multimodal service unavailable")
    if isinstance(e, httpx.HTTPStatusError):
        raise HTTPException(e.response.status_code, e.response.text)
    raise HTTPException(500, str(e))


@router.post("/upload")
async def upload_doc(file: UploadFile = File(...)):
    try:
        return await upload(await file.read(), file.filename)
    except Exception as e:
        _handle(e)


class AskInput(BaseModel):
    question: str


@router.post("/ask")
async def ask_q(body: AskInput):
    try:
        return await ask(body.question)
    except Exception as e:
        _handle(e)


@router.get("/stats")
async def stats():
    try:
        return await get_stats()
    except Exception as e:
        _handle(e)
