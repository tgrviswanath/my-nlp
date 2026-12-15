from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import httpx

from app.core.service import (
    compare_experiments,
    compare_runs,
    get_default_prompt,
    get_samples,
    list_experiments,
    list_runs,
    run_evaluation,
    run_prompt_loop,
)

router = APIRouter(prefix="/api/v1", tags=["eval"])


class EvalInput(BaseModel):
    question: str
    answer: str
    context: list[str] = []
    ground_truth: str = ""
    save: bool = True
    run_label: str = ""


class CompareInput(BaseModel):
    run_id_a: str
    run_id_b: str


class PromptLoopInput(BaseModel):
    prompt_template: str = ""
    label: str = ""


class PromptCompareInput(BaseModel):
    experiment_id_a: str
    experiment_id_b: str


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


@router.get("/eval/runs")
async def eval_runs():
    try:
        return await list_runs()
    except Exception as e:
        _handle(e)


@router.post("/eval/compare")
async def eval_compare(body: CompareInput):
    try:
        return await compare_runs(body.run_id_a, body.run_id_b)
    except Exception as e:
        _handle(e)


@router.get("/eval/prompt-loop/samples")
async def prompt_samples():
    try:
        return await get_samples()
    except Exception as e:
        _handle(e)


@router.get("/eval/prompt-loop/default-prompt")
async def prompt_default():
    try:
        return await get_default_prompt()
    except Exception as e:
        _handle(e)


@router.post("/eval/prompt-loop/run")
async def prompt_run(body: PromptLoopInput):
    try:
        return await run_prompt_loop(body.model_dump())
    except Exception as e:
        _handle(e)


@router.get("/eval/prompt-loop/experiments")
async def prompt_experiments():
    try:
        return await list_experiments()
    except Exception as e:
        _handle(e)


@router.post("/eval/prompt-loop/compare")
async def prompt_compare(body: PromptCompareInput):
    try:
        return await compare_experiments(body.experiment_id_a, body.experiment_id_b)
    except Exception as e:
        _handle(e)
