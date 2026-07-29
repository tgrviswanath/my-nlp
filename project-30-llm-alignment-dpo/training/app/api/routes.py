from fastapi import APIRouter
from pydantic import BaseModel
from app.core.sft_trainer import start_sft, get_status
from app.core.dpo_trainer import start_dpo
from app.core.inference import compare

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
