"""
LLM-as-Judge evaluation.

Uses a local Ollama LLM to score answer quality across 3 dimensions:
  - correctness:   Is the answer factually correct?
  - completeness:  Does it fully answer the question?
  - clarity:       Is it clearly written?

Score range: 1-5 per dimension.
"""
import re
import ollama
from app.core.config import settings


def _extract_score(text: str, label: str) -> int:
    """Extract score like 'Correctness: 4' or 'correctness=3' from text."""
    pattern = rf"{label}[:\s=]+([1-5])"
    m = re.search(pattern, text, re.IGNORECASE)
    if m:
        return int(m.group(1))
    # Fallback: find any standalone digit 1-5 near the label
    idx = text.lower().find(label.lower())
    if idx != -1:
        nearby = text[idx:idx+30]
        m2 = re.search(r"([1-5])", nearby)
        if m2:
            return int(m2.group(1))
    return 3  # neutral fallback


def judge(question: str, answer: str, ground_truth: str = "",
          context: list[str] = None) -> dict:
    """Score answer quality on correctness, completeness, and clarity (1-5 each)."""
    ctx_block = ""
    if context:
        ctx_block = f"\nContext provided:\n" + "\n".join(f"- {c[:200]}" for c in context[:3])

    gt_block = f"\nExpected answer: {ground_truth}" if ground_truth else ""

    prompt = f"""You are an expert evaluator of AI-generated answers.

Question: {question}{gt_block}{ctx_block}

AI Answer: {answer}

Score the answer on these 3 dimensions (1=poor, 5=excellent):
Correctness: <score> - Is the answer factually correct?
Completeness: <score> - Does it fully answer the question?
Clarity: <score> - Is it clearly and concisely written?

Then write one sentence of overall feedback.

Format your response exactly like:
Correctness: X
Completeness: X
Clarity: X
Feedback: <one sentence>"""

    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0, "num_predict": 120},
        )
        raw = resp["message"]["content"].strip()
    except Exception as e:
        return {
            "correctness": 3, "completeness": 3, "clarity": 3,
            "overall": 3.0, "feedback": f"LLM unavailable: {e}", "raw": ""
        }

    correctness = _extract_score(raw, "Correctness")
    completeness = _extract_score(raw, "Completeness")
    clarity = _extract_score(raw, "Clarity")
    overall = round((correctness + completeness + clarity) / 3, 2)

    # Extract feedback line
    feedback = ""
    for line in raw.split("\n"):
        if line.lower().startswith("feedback"):
            feedback = line.split(":", 1)[-1].strip()
            break

    return {
        "correctness": correctness,
        "completeness": completeness,
        "clarity": clarity,
        "overall": overall,
        "feedback": feedback,
        "raw": raw,
    }
