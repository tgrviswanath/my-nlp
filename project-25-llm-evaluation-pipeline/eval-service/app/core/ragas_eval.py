"""
RAGAS-style evaluation metrics implemented from scratch using Ollama.

RAGAS normally requires an OpenAI key. We reimplement the core metrics
using a local Ollama LLM so it works fully offline.

Metrics:
  - faithfulness:       Does the answer only use facts from the context?
  - answer_relevancy:   Is the answer relevant to the question?
  - context_recall:     Does the context contain what's needed to answer?
  - context_precision:  Are the retrieved context chunks actually useful?
"""
import ollama
from app.core.config import settings


def _llm(prompt: str, max_tokens: int = 50) -> str:
    """Call Ollama and return stripped response."""
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0, "num_predict": max_tokens},
        )
        return resp["message"]["content"].strip()
    except Exception as e:
        return f"ERROR: {e}"


def _score_01(text: str) -> float:
    """Extract a 0.0-1.0 score from LLM output."""
    import re
    # Look for decimal like 0.85 or fraction like 4/5
    m = re.search(r"(\d+\.\d+)", text)
    if m:
        return min(1.0, max(0.0, float(m.group(1))))
    m = re.search(r"(\d)/(\d)", text)
    if m:
        return round(int(m.group(1)) / int(m.group(2)), 2)
    # Look for keywords
    low = text.lower()
    if any(w in low for w in ["yes", "high", "fully", "completely"]):
        return 0.9
    if any(w in low for w in ["partially", "somewhat", "mostly"]):
        return 0.6
    if any(w in low for w in ["no", "not", "low", "none"]):
        return 0.1
    return 0.5


def faithfulness(question: str, answer: str, contexts: list[str]) -> dict:
    """Score: does every claim in the answer appear in the context?"""
    ctx = "\n".join(f"- {c}" for c in contexts[:4])
    prompt = (
        f"Context:\n{ctx}\n\n"
        f"Answer: {answer}\n\n"
        f"On a scale 0.0 to 1.0, how faithfully does the answer stick to the context? "
        f"1.0 = every claim is supported, 0.0 = answer contradicts or ignores context. "
        f"Reply with just the score (e.g. 0.85) and a one-sentence reason."
    )
    raw = _llm(prompt, max_tokens=80)
    return {"score": _score_01(raw), "explanation": raw, "metric": "faithfulness"}


def answer_relevancy(question: str, answer: str) -> dict:
    """Score: how relevant is the answer to the question?"""
    prompt = (
        f"Question: {question}\n"
        f"Answer: {answer}\n\n"
        f"On a scale 0.0 to 1.0, how relevant is this answer to the question? "
        f"1.0 = directly answers the question, 0.0 = completely off-topic. "
        f"Reply with just the score and a one-sentence reason."
    )
    raw = _llm(prompt, max_tokens=80)
    return {"score": _score_01(raw), "explanation": raw, "metric": "answer_relevancy"}


def context_recall(question: str, contexts: list[str], ground_truth: str) -> dict:
    """Score: does the context contain the information needed to answer correctly?"""
    if not ground_truth:
        return {"score": None, "explanation": "No ground truth provided", "metric": "context_recall"}
    ctx = "\n".join(f"- {c}" for c in contexts[:4])
    prompt = (
        f"Ground truth answer: {ground_truth}\n"
        f"Retrieved context:\n{ctx}\n\n"
        f"On a scale 0.0 to 1.0, how much of the ground truth answer "
        f"can be inferred from the retrieved context? "
        f"Reply with just the score and a brief reason."
    )
    raw = _llm(prompt, max_tokens=80)
    return {"score": _score_01(raw), "explanation": raw, "metric": "context_recall"}


def context_precision(question: str, contexts: list[str]) -> dict:
    """Score: are the retrieved chunks relevant to the question?"""
    if not contexts:
        return {"score": 0.0, "explanation": "No context provided", "metric": "context_precision"}
    chunk_scores = []
    for i, ctx in enumerate(contexts[:4]):
        prompt = (
            f"Question: {question}\n"
            f"Context chunk: {ctx[:300]}\n\n"
            f"Is this chunk useful for answering the question? Reply: useful / not_useful"
        )
        raw = _llm(prompt, max_tokens=10)
        chunk_scores.append(1.0 if "useful" in raw.lower() and "not" not in raw.lower() else 0.0)
    score = round(sum(chunk_scores) / len(chunk_scores), 2) if chunk_scores else 0.0
    return {"score": score, "chunk_scores": chunk_scores, "metric": "context_precision"}


def evaluate_ragas(question: str, answer: str, contexts: list[str], ground_truth: str = "") -> dict:
    """Run all RAGAS metrics and return combined results."""
    results = {
        "faithfulness": faithfulness(question, answer, contexts),
        "answer_relevancy": answer_relevancy(question, answer),
        "context_recall": context_recall(question, contexts, ground_truth),
        "context_precision": context_precision(question, contexts),
    }
    # Overall score = mean of available numeric scores
    scores = [v["score"] for v in results.values() if isinstance(v.get("score"), float)]
    results["overall"] = round(sum(scores) / len(scores), 3) if scores else None
    return results
