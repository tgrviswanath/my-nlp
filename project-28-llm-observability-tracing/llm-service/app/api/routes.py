from fastapi import APIRouter
from pydantic import BaseModel
from app.core.rag import ingest, ask
from app.core.cost_tracker import record, get_report

router = APIRouter(prefix="/api/v1/llm", tags=["observability"])


class IngestInput(BaseModel):
    text: str
    doc_name: str


class AskInput(BaseModel):
    question: str
    session_id: str = "default"


@router.post("/ingest")
def ingest_doc(body: IngestInput):
    return ingest(body.text, body.doc_name)


@router.post("/ask")
def ask_question(body: AskInput):
    return ask(body.question, body.session_id)


@router.get("/cost")
def cost_report():
    return get_report()


@router.post("/record-cost")
def record_cost(model: str, input_tokens: int, output_tokens: int, trace_id: str = ""):
    return record(model, input_tokens, output_tokens, trace_id)
