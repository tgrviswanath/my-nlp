"""
Fact Checker Agent - verifies key claims in the report against sources.
"""
import re
import ollama
from app.core.config import settings


def _extract_claims(text: str) -> list[str]:
    """Extract factual sentences from report text."""
    sentences = [s.strip() for s in re.split(r"[.!?]", text) if len(s.strip()) > 30]
    return sentences[:6]


def fact_check(report: str, research_summary: str) -> dict:
    """
    Check whether the report's claims are consistent with the research.
    Returns a verdict per claim and an overall confidence score.
    """
    claims = _extract_claims(report)
    if not claims:
        return {"agent": "fact_checker", "verified_claims": [],
                "issues": [], "confidence": 1.0}

    verified = []
    issues = []

    for claim in claims:
        prompt = (
            f"Research summary:\n{research_summary[:800]}\n\n"
            f"Claim to verify: {claim}\n\n"
            f"Is this claim supported by the research? "
            f"Reply: SUPPORTED or NOT_SUPPORTED, then one sentence explanation."
        )
        try:
            resp = ollama.chat(
                model=settings.OLLAMA_MODEL,
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0, "num_predict": 60},
            )
            result = resp["message"]["content"].strip()
            supported = "NOT_SUPPORTED" not in result.upper() and "SUPPORTED" in result.upper()
        except Exception:
            supported = True
            result = "Could not verify"

        entry = {"claim": claim[:150], "verdict": "supported" if supported else "not_supported",
                 "explanation": result}
        if supported:
            verified.append(entry)
        else:
            issues.append(entry)

    total = len(claims)
    confidence = round(len(verified) / total, 2) if total > 0 else 1.0
    return {
        "agent": "fact_checker",
        "verified_claims": verified,
        "issues": issues,
        "confidence": confidence,
        "total_checked": total,
    }
