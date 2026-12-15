from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import httpx

from app.core.auth import require_api_key
from app.core.service import (
    compare_strategies,
    get_stats,
    ingest,
    query_rag,
    stream_rag,
)

router = APIRouter(
    prefix="/api/v1",
    tags=["rag"],
    dependencies=[Depends(require_api_key)],
)


def _handle(e):
    if isinstance(e, httpx.ConnectError):
        raise HTTPException(503, "RAG service unavailable")
    if isinstance(e, httpx.HTTPStatusError):
        raise HTTPException(e.response.status_code, e.response.text)
    raise HTTPException(500, str(e))


class QueryInput(BaseModel):
    question: str
    strategy: str = "hybrid"
    rerank: bool = True


class IngestInput(BaseModel):
    text: str
    source: str = "doc"


@router.post("/rag/query")
async def rag_query(body: QueryInput):
    try:
        return await query_rag(body.question, body.strategy, body.rerank)
    except Exception as e:
        _handle(e)


@router.post("/rag/query/stream")
async def rag_query_stream(body: QueryInput):
    """Proxy SSE answer stream from the RAG service."""
    try:
        return StreamingResponse(
            stream_rag(body.question, body.strategy, body.rerank),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )
    except Exception as e:
        _handle(e)


@router.post("/rag/compare")
async def compare(body: QueryInput):
    try:
        return await compare_strategies(body.question)
    except Exception as e:
        _handle(e)


@router.post("/rag/ingest")
async def ingest_doc(body: IngestInput):
    try:
        return await ingest(body.text, body.source)
    except Exception as e:
        _handle(e)


@router.get("/rag/stats")
async def stats():
    try:
        return await get_stats()
    except Exception as e:
        _handle(e)
