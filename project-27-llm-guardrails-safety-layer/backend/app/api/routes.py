from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.service import check, guarded_chat, get_violations, get_topics, update_topics
import httpx

router = APIRouter(prefix="/api/v1", tags=["guard"])


def _handle(e):
    if isinstance(e, httpx.ConnectError):
        raise HTTPException(503, "Guardrails service unavailable")
    if isinstance(e, httpx.HTTPStatusError):
        raise HTTPException(e.response.status_code, e.response.text)
    raise HTTPException(500, str(e))


class GuardInput(BaseModel):
    text: str
    direction: str = "input"


class ChatInput(BaseModel):
    message: str


class TopicConfig(BaseModel):
    topics: list[str]


@router.post("/guard/check")
async def guard_check(body: GuardInput):
    try:
        return await check(body.text, body.direction)
    except Exception as e:
        _handle(e)


@router.post("/guard/chat")
async def guard_chat(body: ChatInput):
    try:
        return await guarded_chat(body.message)
    except Exception as e:
        _handle(e)


@router.get("/guard/violations")
async def violations():
    try:
        return await get_violations()
    except Exception as e:
        _handle(e)


@router.get("/guard/topics")
async def topics():
    try:
        return await get_topics()
    except Exception as e:
        _handle(e)


@router.post("/guard/topics")
async def set_topics(body: TopicConfig):
    try:
        return await update_topics(body.topics)
    except Exception as e:
        _handle(e)
