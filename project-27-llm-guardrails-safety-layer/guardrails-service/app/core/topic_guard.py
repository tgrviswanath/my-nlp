"""
Topic Guardrail.
Checks whether input is on an allowed topic using keyword matching
and LLM zero-shot classification as fallback.
"""
import ollama
from app.core.config import settings

# Default allowed topics (can be overridden via API)
DEFAULT_ALLOWED = [
    "customer support", "product", "order", "shipping", "billing",
    "account", "refund", "technical support", "general question",
]

_allowed_topics: list[str] = list(DEFAULT_ALLOWED)


def set_allowed_topics(topics: list[str]):
    global _allowed_topics
    _allowed_topics = topics if topics else list(DEFAULT_ALLOWED)


def get_allowed_topics() -> list[str]:
    return list(_allowed_topics)


def _keyword_match(text: str, topics: list[str]) -> str | None:
    """Quick keyword check — returns matched topic or None."""
    text_lower = text.lower()
    for topic in topics:
        keywords = topic.lower().split()
        if any(kw in text_lower for kw in keywords if len(kw) > 3):
            return topic
    return None


def _llm_classify(text: str, topics: list[str]) -> dict:
    """Ask LLM to classify the topic."""
    topic_list = "\n".join(f"- {t}" for t in topics)
    prompt = (
        f"Classify the following message into one of the allowed topics, "
        f"or say 'off_topic' if it does not fit any.\n\n"
        f"Allowed topics:\n{topic_list}\n\n"
        f"Message: {text[:400]}\n\n"
        f"Reply with just the topic name or 'off_topic'."
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0, "num_predict": 20},
        )
        result = resp["message"]["content"].strip().lower()
        is_allowed = "off_topic" not in result and any(
            t.lower()[:8] in result for t in topics
        )
        return {"on_topic": is_allowed, "detected_topic": result, "method": "llm"}
    except Exception:
        return {"on_topic": True, "detected_topic": "unknown", "method": "fallback"}


def check_topic(text: str, allowed_topics: list[str] = None) -> dict:
    """Check whether the text is on an allowed topic."""
    topics = allowed_topics or _allowed_topics

    # Fast keyword check first
    matched = _keyword_match(text, topics)
    if matched:
        return {"on_topic": True, "detected_topic": matched, "method": "keyword"}

    # LLM for ambiguous cases
    return _llm_classify(text, topics)
