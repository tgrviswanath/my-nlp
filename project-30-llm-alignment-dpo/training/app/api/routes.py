from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.dpo_trainer import start_dpo
from app.core.feedback import (
    add_feedback,
    feedback_stats,
    list_feedback,
    list_pairs,
)
from app.core.inference import compare
from app.core.sft_trainer import get_status, start_sft

router = APIRouter(prefix="/api/v1/train", tags=["training"])


@router.post("/sft")
def train_sft():
    return start_sft()


@router.post("/dpo")
def train_dpo():
    return start_dpo()


@router.get("/status")
def status():
    return get_status()


class InferInput(BaseModel):
    prompt: str


@router.post("/compare")
def compare_models(body: InferInput):
    return compare(body.prompt)


class FeedbackInput(BaseModel):
    prompt: str
    model: str
    response: str
    rating: str  # up | down


@router.post("/feedback")
def submit_feedback(body: FeedbackInput):
    result = add_feedback(body.prompt, body.model, body.response, body.rating)
    if result.get("error"):
        raise HTTPException(400, result["error"])
    return result


@router.get("/feedback")
def get_feedback():
    return {"feedback": list_feedback(), "stats": feedback_stats()}


@router.get("/feedback/pairs")
def get_pairs():
    return {"pairs": list_pairs(), "stats": feedback_stats()}


@router.get("/feedback/stats")
def get_feedback_stats():
    return feedback_stats()
