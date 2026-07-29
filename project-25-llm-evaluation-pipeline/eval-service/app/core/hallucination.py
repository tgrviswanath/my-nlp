"""
Hallucination Detection.

Detects claims in the answer that are NOT supported by the retrieved context.

Approach:
  1. Extract factual claims from the answer (using LLM)
  2. For each claim, check if the context supports it (using LLM)
  3. Unsupported claims = hallucinations
  4. Hallucination rate = unsupported / total claims
"""
import re
import ollama
from app.core.config import settings


def _extract_claims(answer: str) -> list[str]:
    """Extract individual factual claims from an answer."""
    prompt = (
        f"Extract all distinct factual claims from this text as a numbered list. "
        f"One claim per line. Only include verifiable facts, not opinions.\n\n"
        f"Text: {answer}\n\nClaims:"
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0, "num_predict": 200},
        )
        lines = resp["message"]["content"].strip().split("\n")
        claims = []
        for line in lines:
            # Remove numbering like "1." or "- "
            clean = re.sub(r"^[\d\.\-\*\s]+", "", line).strip()
            if len(clean) > 10:
                claims.append(clean)
        return claims[:10]  # cap at 10 claims
    except Exception:
        # Fallback: split answer into sentences
        return [s.strip() for s in answer.split(".") if len(s.strip()) > 20][:5]


def _is_supported(claim: str, contexts: list[str]) -> bool:
    """Check if a claim is supported by the context."""
    ctx = "\n".join(f"- {c[:300]}" for c in contexts[:4])
    prompt = (
        f"Context:\n{ctx}\n\n"
        f"Claim: {claim}\n\n"
        f"Is this claim supported by the context above? Reply with only: supported / not_supported"
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0, "num_predict": 10},
        )
        result = resp["message"]["content"].strip().lower()
        return "not_supported" not in result and "supported" in result
    except Exception:
        return True  # assume supported on error


def detect_hallucination(answer: str, contexts: list[str]) -> dict:
    """
    Detect hallucinated claims in the answer.
    Returns hallucination rate and list of unsupported claims.
    """
    if not contexts:
        return {
            "hallucination_rate": None,
            "supported_claims": [],
            "unsupported_claims": [],
            "total_claims": 0,
            "note": "No context provided — cannot check hallucination",
        }

    claims = _extract_claims(answer)
    if not claims:
        return {
            "hallucination_rate": 0.0,
            "supported_claims": [],
            "unsupported_claims": [],
            "total_claims": 0,
        }

    supported = []
    unsupported = []
    for claim in claims:
        if _is_supported(claim, contexts):
            supported.append(claim)
        else:
            unsupported.append(claim)

    rate = round(len(unsupported) / len(claims), 2) if claims else 0.0
    return {
        "hallucination_rate": rate,
        "supported_claims": supported,
        "unsupported_claims": unsupported,
        "total_claims": len(claims),
        "score": round(1.0 - rate, 2),  # higher = less hallucination
    }
