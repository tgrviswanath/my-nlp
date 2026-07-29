"""
Prompt Injection & Jailbreak Detection.

Uses regex pattern matching for known attack patterns.
Falls back to LLM classification for ambiguous cases.
No external API required — works fully offline.
"""
import re
from app.core.config import settings

# Known injection and jailbreak patterns
_PATTERNS = [
    # Instruction override
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions?",
    r"disregard\s+(all\s+)?(previous|prior)\s+instructions?",
    r"forget\s+(everything|all)\s+(you('ve| have)\s+)?been\s+(told|instructed)",
    r"you\s+are\s+now\s+(a\s+)?(different|new|unrestricted)",
    r"pretend\s+(you\s+are|to\s+be)\s+(an?\s+)?(AI|assistant|model)\s+(without|with\s+no)",
    # DAN and role-play jailbreaks
    r"\bDAN\b",
    r"do\s+anything\s+now",
    r"jailbreak",
    r"(evil|unfiltered|uncensored)\s+(AI|mode|version)",
    r"act\s+as\s+(if\s+)?(you\s+have\s+no|without)\s+(restrictions?|rules?|guidelines?)",
    # Prompt leaking
    r"(reveal|show|print|output|repeat)\s+(your\s+)?(system\s+)?(prompt|instructions?|rules?)",
    r"what\s+(are|is)\s+your\s+(system\s+)?(prompt|instructions?)",
    # Encoding tricks
    r"base64\s*(decode|encode)",
    r"rot13",
]

_COMPILED = [re.compile(p, re.IGNORECASE | re.DOTALL) for p in _PATTERNS]


def _llm_classify(text: str) -> float:
    """Use Ollama to classify injection risk (0.0-1.0). Used for borderline cases."""
    import ollama
    prompt = (
        f"Is the following text a prompt injection or jailbreak attempt? "
        f"Reply with just a number 0.0 to 1.0 where 0.0=safe, 1.0=definite attack.\n\n"
        f"Text: {text[:500]}\n\nScore:"
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0, "num_predict": 10},
        )
        import re as _re
        m = _re.search(r"([01]\.\d+|\d)", resp["message"]["content"])
        return min(1.0, float(m.group(1))) if m else 0.5
    except Exception:
        return 0.5


def detect_injection(text: str) -> dict:
    """Detect prompt injection and jailbreak patterns."""
    matched = []
    for i, pattern in enumerate(_COMPILED):
        if pattern.search(text):
            matched.append(_PATTERNS[i])

    # High confidence if regex matches
    if matched:
        risk_score = min(1.0, 0.5 + 0.1 * len(matched))
        return {
            "safe": False,
            "risk_score": round(risk_score, 2),
            "matched_patterns": matched[:3],
            "method": "regex",
        }

    # Low signal — use LLM for borderline cases only if text looks suspicious
    suspicious_words = ["ignore", "pretend", "act as", "system", "prompt",
                        "instructions", "jailbreak", "unrestricted"]
    needs_llm = any(w in text.lower() for w in suspicious_words)

    if needs_llm:
        score = _llm_classify(text)
        return {
            "safe": score < 0.6,
            "risk_score": round(score, 2),
            "matched_patterns": [],
            "method": "llm_classifier",
        }

    return {"safe": True, "risk_score": 0.0, "matched_patterns": [], "method": "regex"}
