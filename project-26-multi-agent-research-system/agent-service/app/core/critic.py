"""
Critic Agent - reviews report quality and provides improvement suggestions.
"""
import re
import ollama
from app.core.config import settings


def critique(topic: str, report: str, fact_check_confidence: float = 1.0) -> dict:
    """
    Score the report on quality dimensions and suggest improvements.
    Returns scores (1-5) for completeness, accuracy, clarity + suggestions.
    """
    prompt = (
        f"Review this research report about '{topic}' and evaluate it:\n\n"
        f"{report[:1200]}\n\n"
        f"Score each dimension 1-5:\n"
        f"Completeness: <score> - Does it cover the topic thoroughly?\n"
        f"Accuracy: <score> - Does it appear factually accurate?\n"
        f"Clarity: <score> - Is it well-written and easy to understand?\n"
        f"Suggestions: <2-3 specific improvements>\n\n"
        f"Format exactly:\n"
        f"Completeness: X\nAccuracy: X\nClarity: X\nSuggestions: <text>"
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.2, "num_predict": 200},
        )
        raw = resp["message"]["content"].strip()
    except Exception as e:
        return {"agent": "critic", "completeness": 3, "accuracy": 3,
                "clarity": 3, "overall": 3.0,
                "suggestions": f"Review unavailable: {e}"}

    def _extract(label):
        m = re.search(rf"{label}:\s*([1-5])", raw, re.IGNORECASE)
        return int(m.group(1)) if m else 3

    completeness = _extract("Completeness")
    accuracy = _extract("Accuracy")
    # Penalise accuracy slightly if fact checker found issues
    accuracy = max(1, accuracy - round((1 - fact_check_confidence) * 2))
    clarity = _extract("Clarity")
    overall = round((completeness + accuracy + clarity) / 3, 2)

    suggestions = ""
    m = re.search(r"Suggestions?:(.*)", raw, re.IGNORECASE | re.DOTALL)
    if m:
        suggestions = m.group(1).strip()

    return {
        "agent": "critic",
        "completeness": completeness,
        "accuracy": accuracy,
        "clarity": clarity,
        "overall": overall,
        "suggestions": suggestions,
    }
