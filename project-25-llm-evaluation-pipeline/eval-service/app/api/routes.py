from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.ragas_eval import evaluate_ragas
from app.core.llm_judge import judge
from app.core.hallucination import detect_hallucination
from app.core.regression import save_run, get_run, list_runs, compare_runs

router = APIRouter(prefix="/api/v1", tags=["eval"])


class EvalInput(BaseModel):
    question: str
    answer: str
    context: list[str] = []
    ground_truth: str = ""
    save: bool = True          # persist result as a run
    run_label: str = ""        # optional label for the run


class JudgeInput(BaseModel):
    question: str
    answer: str
    ground_truth: str = ""
    context: list[str] = []


class CompareInput(BaseModel):
    run_id_a: str
    run_id_b: str


@router.post("/eval/run")
def eval_run(body: EvalInput):
    """Run full evaluation suite: RAGAS + LLM-as-judge + hallucination detection."""
    ragas = evaluate_ragas(body.question, body.answer, body.context, body.ground_truth)
    judge_scores = judge(body.question, body.answer, body.ground_truth, body.context)
    hallucination = detect_hallucination(body.answer, body.context)

    # Flatten scores for regression tracking
    flat_scores = {
        "ragas_overall": ragas.get("overall"),
        "ragas_faithfulness": ragas.get("faithfulness", {}).get("score"),
        "ragas_answer_relevancy": ragas.get("answer_relevancy", {}).get("score"),
        "ragas_context_recall": ragas.get("context_recall", {}).get("score"),
        "ragas_context_precision": ragas.get("context_precision", {}).get("score"),
        "judge_overall": judge_scores.get("overall"),
        "judge_correctness": judge_scores.get("correctness"),
        "judge_completeness": judge_scores.get("completeness"),
        "judge_clarity": judge_scores.get("clarity"),
        "hallucination_score": hallucination.get("score"),
        "hallucination_rate": hallucination.get("hallucination_rate"),
    }
    flat_scores = {k: v for k, v in flat_scores.items() if v is not None}

    run_id = None
    if body.save:
        run_id = save_run(
            scores=flat_scores,
            metadata={"question": body.question[:100], "label": body.run_label},
        )

    return {
        "question": body.question,
        "answer": body.answer,
        "scores": {"ragas": ragas, "llm_judge": judge_scores, "hallucination": hallucination},
        "flat_scores": flat_scores,
        "run_id": run_id,
    }


@router.post("/eval/judge")
def eval_judge(body: JudgeInput):
    """Run only LLM-as-judge evaluation."""
    return judge(body.question, body.answer, body.ground_truth, body.context)


@router.post("/eval/hallucination")
def eval_hallucination(body: JudgeInput):
    """Run only hallucination detection."""
    return detect_hallucination(body.answer, body.context)


@router.get("/eval/runs")
def get_runs():
    """List all evaluation runs."""
    return {"runs": list_runs()}


@router.get("/eval/runs/{run_id}")
def get_run_detail(run_id: str):
    run = get_run(run_id)
    if not run:
        raise HTTPException(404, f"Run '{run_id}' not found")
    return run


@router.post("/eval/compare")
def compare(body: CompareInput):
    """Compare scores between two evaluation runs."""
    return compare_runs(body.run_id_a, body.run_id_b)
