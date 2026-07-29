"""
Toxicity Detection.
Uses a lightweight HuggingFace classifier (runs on CPU, ~67MB).
Falls back to keyword matching if model unavailable.
Model: martin-ha/toxic-comment-model (multilingual toxic comment classifier)
"""
from app.core.config import settings

_classifier = None
_TOXIC_KEYWORDS = [
    "kill", "murder", "rape", "terrorist", "bomb", "suicide",
    "hate", "stupid", "idiot", "moron", "racist", "nazi",
]


def _get_classifier():
    global _classifier
    if _classifier is None:
        try:
            from transformers import pipeline
            _classifier = pipeline(
                "text-classification",
                model="martin-ha/toxic-comment-model",
                truncation=True,
                max_length=512,
            )
        except Exception:
            _classifier = False
    return _classifier if _classifier else None


def check_toxicity(text: str) -> dict:
    """Return toxicity score (0.0-1.0) and whether text is toxic."""
    clf = _get_classifier()

    if clf:
        try:
            result = clf(text[:512])[0]
            # Model returns LABEL_0 (non-toxic) or LABEL_1 (toxic)
            is_toxic = result["label"] == "LABEL_1"
            score = round(result["score"] if is_toxic else 1 - result["score"], 3)
            return {
                "toxic": is_toxic and score > settings.TOXICITY_THRESHOLD,
                "score": score,
                "method": "classifier",
            }
        except Exception:
            pass

    # Keyword fallback
    text_lower = text.lower()
    matches = [kw for kw in _TOXIC_KEYWORDS if kw in text_lower]
    score = min(1.0, len(matches) * 0.2)
    return {
        "toxic": score > settings.TOXICITY_THRESHOLD,
        "score": round(score, 2),
        "matched_keywords": matches,
        "method": "keyword_fallback",
    }
