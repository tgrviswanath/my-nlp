from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.service import start_sft, start_dpo, get_status, compare
import httpx

router = APIRouter(prefix="/api/v1", tags=["training"])


def _handle(e):
    if isinstance(e, httpx.ConnectError):
        raise HTTPException(503, "Training service unavailable")
    if isinstance(e, httpx.HTTPStatusError):
        raise HTTPException(e.response.status_code, e.response.text)
    raise HTTPException(500, str(e))


@router.post("/train/sft")
async def train_sft():
    try:
        return await start_sft()
    except Exception as e:
        _handle(e)


@router.post("/train/dpo")
async def train_dpo():
    try:
        return await start_dpo()
    except Exception as e:
        _handle(e)


@router.get("/train/status")
async def status():
    try:
        return await get_status()
    except Exception as e:
        _handle(e)


class CompareInput(BaseModel):
    prompt: str


@router.post("/train/compare")
async def compare_models(body: CompareInput):
    try:
        return await compare(body.prompt)
    except Exception as e:
        _handle(e)
