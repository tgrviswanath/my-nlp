"""
Prompt–Eval Loop.

1. Keep a fixed eval set (question / context / ground_truth).
2. Apply a generation prompt template → Ollama produces answers.
3. Score answers with the existing eval suite (averaged).
4. Persist experiments so you can compare prompt A vs prompt B.

This is the "change prompt → re-measure → keep the winner" workflow.
"""
from __future__ import annotations

import datetime
import json
import uuid
from pathlib import Path

import ollama

from app.core.config import settings
from app.core.hallucination import detect_hallucination
from app.core.llm_judge import judge
from app.core.ragas_eval import evaluate_ragas
from app.core.regression import save_run

_DATA_DIR = Path(settings.DATA_DIR)
_SAMPLES_PATH = _DATA_DIR / "eval_samples.json"
_EXPERIMENTS_PATH = _DATA_DIR / "prompt_experiments.json"

DEFAULT_PROMPT = (
    "Answer the question using ONLY the context below. "
    "Be concise and factual. If the context is insufficient, say you don't know.\n\n"
    "Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"
)

DEFAULT_SAMPLES = [
    {
        "id": "s1",
        "question": "What is the capital of France?",
        "context": [
            "France is a country in Western Europe. Its capital and largest city is Paris."
        ],
        "ground_truth": "Paris is the capital of France.",
    },
    {
        "id": "s2",
        "question": "What does RAG stand for in AI?",
        "context": [
            "Retrieval-Augmented Generation (RAG) combines a retriever with a generator LLM "
            "so answers are grounded in external documents."
        ],
        "ground_truth": "Retrieval-Augmented Generation",
    },
    {
        "id": "s3",
        "question": "Name one benefit of hybrid search.",
        "context": [
            "Hybrid search merges dense vector retrieval with sparse keyword search (BM25) "
            "using fusion methods such as Reciprocal Rank Fusion (RRF)."
        ],
        "ground_truth": "It combines semantic and keyword matching for better recall/precision.",
    },
]


def _ensure_dir() -> None:
    _DATA_DIR.mkdir(parents=True, exist_ok=True)


def _load_json(path: Path, default):
    _ensure_dir()
    if not path.exists():
        return default
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _save_json(path: Path, data) -> None:
    _ensure_dir()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_samples() -> list[dict]:
    samples = _load_json(_SAMPLES_PATH, None)
    if not samples:
        _save_json(_SAMPLES_PATH, DEFAULT_SAMPLES)
        return list(DEFAULT_SAMPLES)
    return samples


def set_samples(samples: list[dict]) -> list[dict]:
    cleaned = []
    for i, s in enumerate(samples):
        cleaned.append(
            {
                "id": s.get("id") or f"s{i+1}",
                "question": s["question"],
                "context": s.get("context") or [],
                "ground_truth": s.get("ground_truth") or "",
            }
        )
    _save_json(_SAMPLES_PATH, cleaned)
    return cleaned


def list_experiments() -> list[dict]:
    data = _load_json(_EXPERIMENTS_PATH, {"experiments": []})
    experiments = data.get("experiments", [])
    return sorted(experiments, key=lambda e: e.get("timestamp", ""), reverse=True)


def get_experiment(exp_id: str) -> dict | None:
    for e in list_experiments():
        if e.get("experiment_id") == exp_id:
            return e
    return None


def _generate(prompt_template: str, question: str, context: list[str]) -> str:
    ctx = "\n".join(context) if context else "(no context)"
    try:
        prompt = prompt_template.format(question=question, context=ctx)
    except KeyError:
        # Allow templates that only use {question}
        prompt = prompt_template.replace("{question}", question).replace("{context}", ctx)

    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.1, "num_predict": 200},
        )
        return resp["message"]["content"].strip()
    except Exception as e:
        return f"[generation error: {e}]"


def _score_sample(question: str, answer: str, context: list[str], ground_truth: str) -> dict:
    ragas = evaluate_ragas(question, answer, context, ground_truth)
    judge_scores = judge(question, answer, ground_truth, context)
    hallucination = detect_hallucination(answer, context)
    flat = {
        "ragas_overall": ragas.get("overall"),
        "ragas_faithfulness": (ragas.get("faithfulness") or {}).get("score"),
        "ragas_answer_relevancy": (ragas.get("answer_relevancy") or {}).get("score"),
        "judge_overall": judge_scores.get("overall"),
        "hallucination_score": hallucination.get("score"),
    }
    return {k: v for k, v in flat.items() if v is not None}


def _mean_scores(rows: list[dict]) -> dict:
    keys = set()
    for r in rows:
        keys.update(r.keys())
    out = {}
    for k in keys:
        vals = [r[k] for r in rows if isinstance(r.get(k), (int, float))]
        if vals:
            out[k] = round(sum(vals) / len(vals), 4)
    return out


def run_prompt_loop(
    prompt_template: str,
    label: str = "",
    samples: list[dict] | None = None,
) -> dict:
    """
    Generate answers with the given prompt, evaluate each sample, persist experiment.
    """
    samples = samples or get_samples()
    if not samples:
        return {"error": "No eval samples configured"}

    template = (prompt_template or "").strip() or DEFAULT_PROMPT
    per_sample = []
    score_rows = []

    for s in samples:
        answer = _generate(template, s["question"], s.get("context") or [])
        scores = _score_sample(
            s["question"], answer, s.get("context") or [], s.get("ground_truth") or ""
        )
        score_rows.append(scores)
        per_sample.append(
            {
                "id": s.get("id"),
                "question": s["question"],
                "answer": answer,
                "scores": scores,
            }
        )

    aggregate = _mean_scores(score_rows)
    exp_id = str(uuid.uuid4())[:8]
    run_id = save_run(
        scores=aggregate,
        metadata={
            "label": label or f"prompt-{exp_id}",
            "type": "prompt_loop",
            "experiment_id": exp_id,
            "prompt_preview": template[:160],
        },
        run_id=exp_id,
    )

    experiment = {
        "experiment_id": exp_id,
        "run_id": run_id,
        "label": label or f"prompt-{exp_id}",
        "timestamp": datetime.datetime.now().isoformat(),
        "prompt_template": template,
        "aggregate_scores": aggregate,
        "n_samples": len(samples),
        "samples": per_sample,
    }

    data = _load_json(_EXPERIMENTS_PATH, {"experiments": []})
    data.setdefault("experiments", []).append(experiment)
    _save_json(_EXPERIMENTS_PATH, data)

    return experiment


def compare_experiments(exp_id_a: str, exp_id_b: str) -> dict:
    a = get_experiment(exp_id_a)
    b = get_experiment(exp_id_b)
    if not a:
        return {"error": f"Experiment '{exp_id_a}' not found"}
    if not b:
        return {"error": f"Experiment '{exp_id_b}' not found"}

    scores_a = a.get("aggregate_scores") or {}
    scores_b = b.get("aggregate_scores") or {}
    deltas = {}
    for key in set(list(scores_a) + list(scores_b)):
        va, vb = scores_a.get(key), scores_b.get(key)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            delta = round(vb - va, 4)
            deltas[key] = {
                "run_a": va,
                "run_b": vb,
                "delta": delta,
                "direction": (
                    "improved"
                    if delta > 0.02
                    else "regressed"
                    if delta < -0.02
                    else "stable"
                ),
            }

    return {
        "experiment_a": {
            "id": exp_id_a,
            "label": a.get("label"),
            "prompt_preview": (a.get("prompt_template") or "")[:200],
        },
        "experiment_b": {
            "id": exp_id_b,
            "label": b.get("label"),
            "prompt_preview": (b.get("prompt_template") or "")[:200],
        },
        "deltas": deltas,
        "summary": {
            "improved": sum(1 for d in deltas.values() if d["direction"] == "improved"),
            "regressed": sum(1 for d in deltas.values() if d["direction"] == "regressed"),
            "stable": sum(1 for d in deltas.values() if d["direction"] == "stable"),
        },
        "recommendation": _recommend(a, b, deltas),
    }


def _recommend(a: dict, b: dict, deltas: dict) -> str:
    """Prefer the prompt with higher ragas_overall / judge_overall."""
    keys = ["ragas_overall", "judge_overall", "ragas_faithfulness"]
    score_a = score_b = 0.0
    n = 0
    for k in keys:
        if k in deltas:
            score_a += deltas[k]["run_a"]
            score_b += deltas[k]["run_b"]
            n += 1
    if n == 0:
        return "Not enough overlapping metrics to recommend."
    if score_b > score_a + 0.02:
        return f"Prefer experiment B ({b.get('label')}) — higher aggregate quality."
    if score_a > score_b + 0.02:
        return f"Prefer experiment A ({a.get('label')}) — higher aggregate quality."
    return "Prompts are roughly tied on key metrics; pick for style / length."
