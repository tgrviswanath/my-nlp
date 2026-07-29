from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.service import run_evaluation
import httpx

router = APIRouter(prefix="/api/v1", tags=["eval"])


class EvalInput(BaseModel):
    question: str
    answer: str
    context: list[str]
    ground_truth: str = ""


def _handle(e: Exception):
    if isinstance(e, httpx.ConnectError):
        raise HTTPException(status_code=503, detail="Eval service unavailable")
    if isinstance(e, httpx.HTTPStatusError):
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    raise HTTPException(status_code=500, detail=str(e))


@router.post("/eval/run")
async def eval_run(body: EvalInput):
    try:
        return await run_evaluation(body.model_dump())
    except Exception as e:
        _handle(e)
