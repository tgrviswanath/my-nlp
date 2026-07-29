from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.service import chat, add_doc, get_tools, get_stats
import httpx

router = APIRouter(prefix="/api/v1", tags=["agent"])


def _handle(e):
    if isinstance(e, httpx.ConnectError):
        raise HTTPException(503, "Agent service unavailable")
    if isinstance(e, httpx.HTTPStatusError):
        raise HTTPException(e.response.status_code, e.response.text)
    raise HTTPException(500, str(e))


class ChatInput(BaseModel):
    message: str
    session_id: str = "default"


class DocInput(BaseModel):
    text: str
    source: str = "user"


@router.post("/chat")
async def chat_endpoint(body: ChatInput):
    try:
        return await chat(body.message, body.session_id)
    except Exception as e:
        _handle(e)


@router.post("/docs")
async def docs_endpoint(body: DocInput):
    try:
        return await add_doc(body.text, body.source)
    except Exception as e:
        _handle(e)


@router.get("/tools")
async def tools_endpoint():
    try:
        return await get_tools()
    except Exception as e:
        _handle(e)


@router.get("/stats")
async def stats_endpoint():
    try:
        return await get_stats()
    except Exception as e:
        _handle(e)
